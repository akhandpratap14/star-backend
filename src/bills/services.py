from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.models import Bill, BillStatus, Transaction, User
from src.bills.schemas import BillCreate, BillResponse, BillUpdate
from datetime import datetime
from src.models import CustomerWallet
from src.utility.utils import generate_transaction_reference


def calculate_coins(bill_amount: float) -> int:
    # 5 coins for every ₹10
    return (int(bill_amount) // 10) * 5


async def create_bill(
    db: AsyncSession, bill_data: BillCreate, current_user: User
) -> Bill:
    coins_earned = calculate_coins(bill_data.bill_amount)

    bill = Bill(
        customer_id=current_user.id,
        merchant_id=bill_data.merchant_id,
        bill_image=bill_data.bill_image,
        bill_amount=bill_data.bill_amount,
        status=BillStatus.pending,
    )
    db.add(bill)
    await db.commit()
    await db.refresh(bill)

    transaction = Transaction(
        customer_id=bill.customer_id,
        merchant_id=bill.merchant_id,
        description="Bill Submitted",
        bill_id=bill.id,
        coins_earned=coins_earned,
        coins_redeemed=0,
        transaction_reference=generate_transaction_reference(),
        merchant_coin_id=1,
        tag="earning",
    )
    db.add(transaction)
    await db.commit()

    response = BillResponse.model_validate(bill)
    return response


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

    coins_to_add = calculate_coins(bill_amount)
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
