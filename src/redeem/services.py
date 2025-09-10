# services.py
from src.bills.services import get_merchant_coin
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.redeem.schemas import RedeemRequestCreate, RedeemRequestUpdate
from src.models import (
    CustomerWallet,
    RedeemRequest,
    RedeemRequestStatus,
    Transaction,
    User,
)
from src.utility.utils import generate_transaction_reference


async def create_redeem_request(
    db: AsyncSession, redeem_data: RedeemRequestCreate, current_user: User
) -> RedeemRequest:
    redeem = RedeemRequest(
        merchant_id=redeem_data.merchant_id,
        customer_id=current_user.id,
        redeem_amount=redeem_data.redeem_amount,
        status=RedeemRequestStatus.pending,
    )
    db.add(redeem)
    await db.flush()

    merchant_coin_id = await get_merchant_coin(redeem_data.merchant_id, db)

    transaction = Transaction(
        customer_id=current_user.id,
        merchant_id=redeem_data.merchant_id,
        description="Redeem Request",
        reward_id=redeem_data.reward_id,
        bill_id=None,
        coins_earned=0,
        coins_redeemed=redeem_data.redeem_amount,
        redeem_request_id=redeem.id,
        transaction_reference=generate_transaction_reference(),
        merchant_coin_id=merchant_coin_id,
        tag="spent",
    )
    db.add(transaction)

    await update_customer_wallet(
        db=db,
        customer_id=current_user.id,
        merchant_id=redeem_data.merchant_id,
        redeem_amount=redeem_data.redeem_amount,
    )

    await db.commit()
    await db.refresh(redeem)

    return redeem


async def update_redeem_request(
    db: AsyncSession,
    redeem_id: int,
    redeem_data: RedeemRequestUpdate,
    current_user: User,
) -> RedeemRequest:
    result = await db.execute(
        select(RedeemRequest).where(RedeemRequest.id == redeem_id)
    )
    redeem = result.scalar_one_or_none()

    if not redeem:
        raise HTTPException(status_code=404, detail="Redeem request not found")

    if current_user.type == "customer" and redeem.customer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Unauthorized")

    if current_user.type == "seller" and redeem.merchant_id != current_user.id:
        raise HTTPException(status_code=403, detail="Unauthorized")

    update_fields = redeem_data.model_dump(exclude_unset=True)

    allowed_fields = {
        "customer": {"redeem_amount"},
        "seller": {"status"},
    }.get(current_user.type, set())

    for attr, value in update_fields.items():
        if attr in allowed_fields:

            if attr == "status" and value == RedeemRequestStatus.discard:
                if redeem.status != RedeemRequestStatus.discard: 
                    await refund_customer_wallet_on_discard(db, redeem)

            setattr(redeem, attr, value)

        else:
            raise HTTPException(
                status_code=403, detail=f"{current_user.type} cannot update '{attr}'"
            )

    await db.commit()
    await db.refresh(redeem)
    return redeem

async def update_customer_wallet(
    db: AsyncSession, customer_id: int, merchant_id: int, redeem_amount: float
):
    query = select(CustomerWallet).where(
        CustomerWallet.customer_id == customer_id,
        CustomerWallet.merchant_id == merchant_id,
    )
    result = await db.execute(query)
    wallet = result.scalar_one_or_none()

    if not wallet:
        wallet = CustomerWallet(
            customer_id=customer_id,
            merchant_id=merchant_id,
            total_coins=0,
        )
        db.add(wallet)
        await db.flush()

    coins_to_deduct = redeem_amount

    if wallet.total_coins < coins_to_deduct:
        raise HTTPException(status_code=400, detail="Not enough coins to redeem")

    wallet.total_coins -= coins_to_deduct

    await db.commit()

async def refund_customer_wallet_on_discard(
    db: AsyncSession, redeem: RedeemRequest
):

    query = select(CustomerWallet).where(
        CustomerWallet.customer_id == redeem.customer_id,
        CustomerWallet.merchant_id == redeem.merchant_id,
    )
    result = await db.execute(query)
    wallet = result.scalar_one_or_none()

    if not wallet:
        wallet = CustomerWallet(
            customer_id=redeem.customer_id,
            merchant_id=redeem.merchant_id,
            total_coins=0,
        )
        db.add(wallet)
        await db.flush()

    wallet.total_coins += redeem.redeem_amount


async def update_redeem_request_by_admin(
    db: AsyncSession,
    redeem_id: int,
    status: str,
) -> RedeemRequest:
    result = await db.execute(
        select(RedeemRequest).where(RedeemRequest.id == redeem_id)
    )
    redeem = result.scalar_one_or_none()

    if not redeem:
        raise HTTPException(status_code=404, detail="Redeem request not found")

    if (status == RedeemRequestStatus.approved):
        await update_customer_wallet_by_admin(
            db=db,
            customer_id=redeem.customer_id,
            merchant_id=redeem.merchant_id,
            redeem_amount=redeem.redeem_amount,
        )

    await db.commit()
    await db.refresh(redeem)
    return redeem

async def update_customer_wallet_by_admin(
    db: AsyncSession, 
    customer_id: int, 
    merchant_id: int, 
    redeem_amount: float
):
    query = select(CustomerWallet).where(
        CustomerWallet.customer_id == customer_id,
        CustomerWallet.merchant_id == merchant_id,
    )
    result = await db.execute(query)
    wallet = result.scalar_one_or_none()

    if not wallet:
        wallet = CustomerWallet(
            customer_id=customer_id,
            merchant_id=merchant_id,
            total_coins=0,
        )
        db.add(wallet)
        await db.flush() 

    coins_to_deduct = redeem_amount

    if wallet.total_coins < coins_to_deduct:
        raise HTTPException(status_code=400, detail="Not enough coins to redeem")

    wallet.total_coins -= coins_to_deduct


async def refund_customer_wallet_on_discard_by_admin(
    db: AsyncSession, 
    customer_id: int, 
    merchant_id: int, 
    redeem_amount: float
):

    query = select(CustomerWallet).where(
        CustomerWallet.customer_id == customer_id,
        CustomerWallet.merchant_id == merchant_id,
    )
    result = await db.execute(query)
    wallet = result.scalar_one_or_none()

    if not wallet:
        wallet = CustomerWallet(
            customer_id=customer_id,
            merchant_id=merchant_id,
            total_coins=0,
        )
        db.add(wallet)
        await db.flush()

    wallet.total_coins += redeem_amount

