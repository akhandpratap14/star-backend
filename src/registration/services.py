from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.models import User
from src.registration.schemas import UserRegisterSchema
from src.utility.utils import get_hashed_password


async def get_user_by_email_or_username(
    db_session: AsyncSession, *, email: str
) -> User | None:
    query = select(User).where(email == User.email)
    result = await db_session.execute(query)
    user: User | None = result.scalar_one_or_none()
    return user


async def create_user(
    db_session: AsyncSession, user_schema: UserRegisterSchema
) -> User:
    hashed_paassword = get_hashed_password(user_schema.password)

    new_user = User(
        email=user_schema.email,
        password=hashed_paassword,
        first_name=user_schema.first_name,
        last_name=user_schema.last_name,
        username=user_schema.username,
        mobile_number=user_schema.mobile_number,
        # company=user_schema.company,
        type=user_schema.type,
    )

    db_session.add(new_user)
    await db_session.commit()
    await db_session.refresh(new_user)

    return new_user
