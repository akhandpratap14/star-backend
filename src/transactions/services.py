from sqlalchemy import and_, select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from src.models import MerchantCoin, Transaction, User
from src.transactions.schemas import TransactionOutForCustomer


async def get_all_transactions(
    db: AsyncSession, user: User, filter_by: Optional[str] = None
) -> List[TransactionOutForCustomer]:
    query = (
        select(Transaction, MerchantCoin)
        .join(MerchantCoin, Transaction.merchant_coin_id == MerchantCoin.id)
        .options(
            selectinload(Transaction.bill),
            selectinload(Transaction.redeem_request),
        )
    )

    if filter_by == "bill":
        query = query.where(
            and_(Transaction.customer_id == user.id, Transaction.bill_id.isnot(None))
        )
    elif filter_by == "redeem":
        query = query.where(
            and_(
                Transaction.customer_id == user.id,
                Transaction.redeem_request_id.isnot(None),
            )
        )
    else:
        query = query.where(Transaction.customer_id == user.id)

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
