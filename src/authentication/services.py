from sqlalchemy.ext.asyncio import AsyncSession
from src.database import get_async_session
from src.models import User

# from sqlalchemy import and_, func, or_, select
from sqlalchemy import select, or_
import asyncio


async def get_user_by_login_identifier(
    db_session: AsyncSession, *, login_identifier: str
) -> User | None:

    query = select(User).where(
        or_(User.email == login_identifier, User.username == login_identifier)
    )

    result = await db_session.execute(query)
    user: User | None = result.scalar_one_or_none()

    return user
