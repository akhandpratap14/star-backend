from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.models import MerchantCoin, MerchantProfile, User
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
    hashed_password = get_hashed_password(user_schema.password)

    new_user = User(
        email=user_schema.email,
        password=hashed_password,
        first_name=user_schema.first_name,
        last_name=user_schema.last_name,
        username=user_schema.username,
        mobile_number=user_schema.mobile_number,
        type=user_schema.type,
    )

    db_session.add(new_user)
    await db_session.flush()

    if user_schema.type == "seller":
        new_merchant_profile = MerchantProfile(
            merchant_id=new_user.id,
            store_name=""
        )
        new_merchant_coin = MerchantCoin(
            merchant_id=new_user.id
        )
        db_session.add_all([new_merchant_profile, new_merchant_coin])

    await db_session.commit()
    await db_session.refresh(new_user)

    return new_user

