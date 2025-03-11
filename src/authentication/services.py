from sqlalchemy.ext.asyncio import AsyncSession
from src.database import get_async_session
from src.models import User

# from sqlalchemy import and_, func, or_, select
from sqlalchemy import select, or_, func
import asyncio

from src.utility.utils import verify_password


async def authenticate_user(
    db_session: AsyncSession, user_info: str, password: str
) -> User | None:

    # Introduce a small delay to mitigate user enumeration attacks
    await asyncio.sleep(0.1)

    user: User | None = await get_user_by_login_identifier(
        db_session, user_info=user_info
    )

    if not user:
        return None

    if not verify_password(plain_password=password, hashed_password=user.password):
        return None

    return user


async def get_user_by_login_identifier(
    db_session: AsyncSession, *, user_info: str
) -> User | None:

    query = select(User).where(or_(User.email == user_info, User.username == user_info))

    result = await db_session.execute(query)
    user: User | None = result.scalar_one_or_none()

    return user


async def update_user_last_login(db_session: AsyncSession, *, user: User) -> None:
    user.last_login = func.now()
    await db_session.commit()
