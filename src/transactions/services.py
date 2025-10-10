from enum import Enum
from sqlalchemy import and_, select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from src.models import MerchantCoin, Transaction, User
from src.transactions.schemas import TransactionOutForCustomer

class FilterBy(str, Enum):
    all = "all"
    spent = "spent"
    earning = "earning"


async def get_all_transactions(
    db: AsyncSession,
    user: User,
    filter_by: FilterBy,
) -> List[TransactionOutForCustomer]:

    query = (
        select(Transaction, MerchantCoin)
        .join(MerchantCoin, Transaction.merchant_coin_id == MerchantCoin.id)
        .options(
            selectinload(Transaction.bill),
            selectinload(Transaction.redeem_request),
            selectinload(Transaction.reward),
        )
        .where(Transaction.customer_id == user.id)
    )

    if filter_by == FilterBy.earning:
        query = query.where(Transaction.tag == "earning")
    elif filter_by == FilterBy.spent:
        query = query.where(Transaction.tag == "spent")

    result = await db.execute(query)
    records = result.all()

    transactions: List[TransactionOutForCustomer] = []
    for transaction, merchant_coin in records:
        reward_image = (
            transaction.reward.image
            if transaction.tag == "spent" and transaction.reward
            else None
        )
        reward_name = (
            transaction.reward.rewards_name
            if transaction.tag == "spent" and transaction.reward
            else None
        )

        bill_amount = (
            transaction.bill.bill_amount
            if filter_by != FilterBy.spent and transaction.bill
            else None
        )

        transactions.append(
            TransactionOutForCustomer(
                id=transaction.id,
                description=transaction.description,
                coins_redeemed=transaction.coins_redeemed,
                coins_earned=transaction.coins_earned,
                coin_name=merchant_coin.coin_name,
                tag=transaction.tag,
                coin_symbol=merchant_coin.symbol,
                updated_at=transaction.updated_at,
                status=get_transaction_status(transaction),
                transaction_reference=transaction.transaction_reference,
                reward_image=reward_image,
                reward_name=reward_name,
                bill_amount=bill_amount,
            )
        )

    return transactions

async def get_transactions_by_merchant_id_for_customer(
    db: AsyncSession, current_user: User, merchant_id: int
) -> List[TransactionOutForCustomer]:
    query = (
        select(Transaction, MerchantCoin)
        .join(MerchantCoin, Transaction.merchant_coin_id == MerchantCoin.id)
        .where(
            and_(
                Transaction.customer_id == current_user.id,
                Transaction.merchant_id == merchant_id,
            )
        )
        .options(
            selectinload(Transaction.bill),
            selectinload(Transaction.redeem_request),
        )
    )

    result = await db.execute(query)
    records = result.all()

    return [
        TransactionOutForCustomer(
            id=transaction.id,
            description=transaction.description,
            coins_redeemed=transaction.coins_redeemed,
            coins_earned=transaction.coins_earned,
            coin_name=merchant_coin.coin_name,
            coin_symbol=merchant_coin.symbol,
            updated_at=transaction.updated_at,
            status=get_transaction_status(transaction),
            tag=transaction.tag,
            transaction_reference=transaction.transaction_reference,
        )
        for transaction, merchant_coin in records
    ]


def get_transaction_status(transaction: Transaction) -> str:
    if transaction.bill_id is not None and transaction.bill is not None:
        return transaction.bill.status
    elif (
        transaction.redeem_request_id is not None
        and transaction.redeem_request is not None
    ):
        return transaction.redeem_request.status
    else:
        return "Unknown"
