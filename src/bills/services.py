from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.models import Bill, BillStatus, MerchantCoin, MerchantProfile, Transaction, User
from src.bills.schemas import BillResponse, BillUpdate
from datetime import datetime
from src.models import CustomerWallet
from src.utility.utils import generate_transaction_reference


async def get_merchant_coins(db_session: AsyncSession, merchant_id: int):
    stmt = (
        select(MerchantProfile.earn_coin, MerchantProfile.spent_on)
        .where(MerchantProfile.merchant_id == merchant_id)
    )
    result = await db_session.execute(stmt)
    return result.one_or_none() 

def calculate_coins_partial(bill_amount: float, earn_coin: int, spent_on: int) -> float:
    if spent_on <= 0 or earn_coin <= 0 or bill_amount <= 0:
        return 0.0
    coins = (bill_amount / spent_on) * earn_coin
    return max(coins, 0.0)

async def get_merchant_coin(merchant_id: int, db_session: AsyncSession):
    merchant_coin = await db_session.scalar(
        select(MerchantCoin).where(MerchantCoin.merchant_id == merchant_id)
    )
    if not merchant_coin:
        raise HTTPException(status_code=404, detail="Merchant coin not found")
    
    return merchant_coin.id

async def create_bill(
    db: AsyncSession, bill_data: dict, current_user: User
) -> BillResponse:
    coins = await get_merchant_coins(db, merchant_id=bill_data["merchant_id"])
    if not coins:
        raise HTTPException(status_code=404, detail="Merchant profile not found")

    earn_coin, spent_on = coins
    coins_earned = calculate_coins_partial(bill_data["bill_amount"], earn_coin, spent_on)

    merchant_coin_id = await get_merchant_coin(bill_data["merchant_id"], db)

    try:
        bill = Bill(
            customer_id=current_user.id,
            merchant_id=bill_data["merchant_id"],
            bill_image=bill_data["bill_image"],
            bill_amount=bill_data["bill_amount"],
            status=BillStatus.pending,
        )
        db.add(bill)
        await db.flush() 

        transaction = Transaction(
            customer_id=bill.customer_id,
            merchant_id=bill.merchant_id,
            description="Bill Submitted",
            bill_id=bill.id,
            coins_earned=coins_earned,
            coins_redeemed=0,
            transaction_reference=generate_transaction_reference(),
            merchant_coin_id=merchant_coin_id,
            tag="earning",
        )
        db.add(transaction)

        await db.commit()   
        await db.refresh(bill)

        return BillResponse.model_validate(bill)

    except Exception:
        await db.rollback()
        raise



async def get_all_bills(db: AsyncSession, user: User):
    query = select(Bill)

    if user.type == "customer":
        query = query.where(Bill.customer_id == user.id)
    elif user.type == "seller":
        query = query.where(Bill.merchant_id == user.id)

    result = await db.execute(query)
    return result.scalars().all()


async def update_bill(
    db: AsyncSession, bill_id: int, bill_data: BillUpdate, current_user: User
):
    query = select(Bill).where(Bill.id == bill_id)
    result = await db.execute(query)
    bill = result.scalar_one_or_none()

    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")

    if current_user.type == "customer" and bill.customer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Unauthorized")
    if current_user.type == "seller" and bill.merchant_id != current_user.id:
        raise HTTPException(status_code=403, detail="Unauthorized")

    update_fields = bill_data.model_dump(exclude_unset=True, mode="python")

    if current_user.type == "customer":
        allowed_fields = {"bill_image", "bill_amount"}
    elif current_user.type == "seller":
        allowed_fields = {"status"}
    else:
        allowed_fields = set()

    for attr, value in update_fields.items():
        if attr in allowed_fields:
            setattr(bill, attr, value)
        else:
            raise HTTPException(
                status_code=403,
                detail=f"{current_user.type} cannot update '{attr}'",
            )

    if (
        current_user.type == "seller"
        and BillStatus(update_fields.get("status")) is BillStatus.approved
    ):
        await update_customer_wallet(
            db=db,
            customer_id=bill.customer_id,
            merchant_id=current_user.id,
            bill_amount=bill.bill_amount,
        )

    await db.commit()
    await db.refresh(bill)
    return bill


async def update_customer_wallet(
    db: AsyncSession, customer_id: int, merchant_id: int, bill_amount: float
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
    
    merchant_profile = await db.execute(
        select(MerchantProfile.earn_coin, MerchantProfile.spent_on).where(
            MerchantProfile.merchant_id == merchant_id
        )
    )

    mp = merchant_profile.one_or_none()

    if not mp:
        earn_coin, spent_on = 0, 0
    else:
        earn_coin, spent_on = mp[0], mp[1]

    coins_to_add = calculate_coins_partial(bill_amount, earn_coin, spent_on)

    wallet.total_coins += coins_to_add

    await db.commit()


async def get_bill_by_id(
    db: AsyncSession, bill_id: int, current_user: User
) -> BillResponse:
    query = select(Bill).where(Bill.id == bill_id)
    result = await db.execute(query)
    bill = result.scalar_one_or_none()

    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")

    if current_user.type == "customer" and bill.customer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Unauthorized")
    if current_user.type == "seller" and bill.merchant_id != current_user.id:
        raise HTTPException(status_code=403, detail="Unauthorized")

    return BillResponse.model_validate(bill)
