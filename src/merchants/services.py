from io import BytesIO
import qrcode
from sqlalchemy import and_, exists
from src.merchants.schemas import HomePageResponse, MerchantProfileResponse
from src.models import CustomerWallet, MerchantProfile, Reward, Transaction, User
from src.config import settings
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload


async def create_qr_code(merchant: MerchantProfile):
    link = f"{settings.APP_BASE_URL}/merchnat?id={merchant.merchant_id}&mm={merchant.store_name}"
    print(merchant.store_name)
    print(merchant.about)
    print(link)
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(link)
    qr.make(fit=True)
    img = qr.make_image(fill="black", back_color="white")

    img_io = BytesIO()
    img.save(img_io, "PNG")
    img_io.seek(0)

    return {
        "qr_code": img_io,
    }


async def get_user_with_merchant_profile(user_id: int, db: AsyncSession):
    result = await db.execute(
        select(MerchantProfile)
        .where(MerchantProfile.merchant_id == user_id)
    )
    return result.scalar_one_or_none()


async def get_merchant_profile_with_wallet(
    db: AsyncSession, merchant_id: int, customer_id: int
):
    query = (
        select(MerchantProfile)
        .options(
            selectinload(MerchantProfile.merchant_coin),
            selectinload(MerchantProfile.user),
        )
        .filter(MerchantProfile.merchant_id == merchant_id)
    )
    result = await db.execute(query)
    merchant_profile = result.scalars().first()

    if not merchant_profile:
        return None

    wallet_query = select(CustomerWallet).filter(
        CustomerWallet.merchant_id == merchant_id,
        CustomerWallet.customer_id == customer_id,
    )
    wallet_result = await db.execute(wallet_query)
    customer_wallet = wallet_result.scalars().first()

    return merchant_profile, customer_wallet


async def get_transaction(db: AsyncSession, merchant_id: int, customer_id: int):
    query = select(Transaction).where(
        Transaction.customer_id == customer_id, Transaction.merchant_id == merchant_id
    )
    result = await db.execute(query)
    return result.scalars().all()


async def get_offers_by_merchant_id(db: AsyncSession, merchant_id: int):
    query = select(Reward).where(Reward.merchant_id == merchant_id)
    result = await db.execute(query)
    return result.scalars().all()

async def get_home_page_merchants(db: AsyncSession, limit: int = 5) -> list[MerchantProfileResponse]:
    stmt = (
        select(MerchantProfile)
        .options(selectinload(MerchantProfile.reviews))
        .where(filter_valid_merchants())
        .limit(limit)
    )
    result = await db.execute(stmt)
    merchants = result.scalars().all()

    return [
        MerchantProfileResponse(
            store_name=m.store_name,
            image_url=m.image_url,
            tags=m.tags or [],
            earn_coin=m.earn_coin or 0,
            reviews_count=len(m.reviews),
            merchant_id=m.merchant_id,
            address=m.address,
            spent_on=m.spent_on,
            about=m.about
        )
        for m in merchants
    ]

async def list_merchants_paginated(
    db: AsyncSession, page: int = 1, per_page: int = 10
) -> list[MerchantProfileResponse]:
    
    stmt = (
        select(MerchantProfile)
        .options(selectinload(MerchantProfile.reviews))
        .where(filter_valid_merchants())
        .offset((page - 1) * per_page)
        .limit(per_page)
    )
    result = await db.execute(stmt)
    merchants = result.scalars().all()

    return [
        MerchantProfileResponse(
            store_name=m.store_name,
            image_url=m.image_url,
            tags=m.tags or [],
            earn_coin=m.earn_coin or 0,
            reviews_count=len(m.reviews),
            merchant_id=m.merchant_id,
            address=m.address,
            spent_on=m.spent_on,
            about=m.about
        )
        for m in merchants
    ]




def filter_valid_merchants():
    return and_(
        MerchantProfile.store_name.isnot(None),
        MerchantProfile.image_url.isnot(None),
        MerchantProfile.about.isnot(None),
        exists().where(Reward.merchant_id == MerchantProfile.merchant_id)
    )

