from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from src.models import Transaction, User


async def get_all_transactions(
    db: AsyncSession, user: User, filter_by: Optional[str] = None
) -> List[Transaction]:
    stmt = select(Transaction)

    if filter_by == "bill":
        stmt = stmt.where(
            and_(Transaction.customer_id == user.id, Transaction.bill_id.isnot(None))
        )
    elif filter_by == "redeem":
        stmt = stmt.where(
            and_(
                Transaction.customer_id == user.id,
                Transaction.redeem_request_id.isnot(None),
            )
        )

    result = await db.execute(stmt)
    return result.scalars().all()
