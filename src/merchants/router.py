from io import BytesIO
from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.merchants.schemas import (
    AddSellerRequest,
    CustomerWalletResponse,
    HomePageResponse,
    MerchantCoinResponse,
    MerchantProfileResponse,
    PaginatedMerchantsResponse,
)

from sqlalchemy.orm import selectinload

from src.merchants.services import (
    create_qr_code,
    filter_valid_merchants,
    get_home_page_merchants,
    get_merchant_profile_with_wallet,
    get_offers_by_merchant_id,
    get_transaction,
    get_user_with_merchant_profile,
    list_merchants_paginated,
)
from src.models import CustomerSeller, CustomerWallet, MerchantCoin, MerchantProfile, User
from src.database import get_async_session
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from src.dependencies import get_current_user
from sqlalchemy import func


merchant_router = APIRouter(tags=["Merchnat"])


@merchant_router.get("/merchant-qr", summary="QR Code")
async def merchant_qr(
    current_user: User = Depends(get_current_user),
    db_session: AsyncSession = Depends(get_async_session),
):
    try:
        merchant = await get_user_with_merchant_profile(current_user.id, db_session)
        print("DEBUG USER:", merchant.id, merchant.type)
        print("DEBUG PROFILE:", merchant.merchant_profile)
        if merchant.merchant_profile:
            print("STORE NAME:", merchant.merchant_profile.store_name)
        result = await create_qr_code(merchant)
        qrCode = result["qr_code"]
        return StreamingResponse(
            qrCode,
            media_type="image/png",
            headers={"Content-Disposition": f"attachment; filename=qr.png"},
        )
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@merchant_router.get("/merchant/{merchant_id}", summary="QR Code")
async def get_merchant_by_id(
    merchant_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session),
):
    merchant_profile, customer_wallet = await get_merchant_profile_with_wallet(
        db, merchant_id, current_user.id
    )
    transactions = await get_transaction(db, merchant_id, current_user.id)

    offer = await get_offers_by_merchant_id(db, merchant_id)

    if not merchant_profile:
        raise HTTPException(status_code=404, detail="Merchant not found")

    return {
        "id": merchant_profile.id,
        "store_name": merchant_profile.store_name,
        "merchant_coin": MerchantCoinResponse(
            coin_id=merchant_profile.merchant_coin.id,
            coin_name=merchant_profile.merchant_coin.coin_name,
            coin_symbol=merchant_profile.merchant_coin.symbol,
            image=merchant_profile.merchant_coin.image,
        ),
        "customer_wallet": CustomerWalletResponse(
            total_coins=customer_wallet.total_coins if customer_wallet else 0
        ),
        "transactions": transactions,
        "offers": offer,
    }


@merchant_router.post("/add")
def add_seller_to_customer(
    payload: AddSellerRequest,
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != "customer":
        raise HTTPException(status_code=403, detail="Only customers can add sellers.")

    seller = (
        db.query(User)
        .filter(User.id == payload.seller_id, User.role == "seller")
        .first()
    )
    if not seller:
        raise HTTPException(status_code=404, detail="Seller not found.")

    existing = (
        db.query(CustomerSeller)
        .filter_by(customer_id=current_user.id, seller_id=seller.id)
        .first()
    )

    if existing:
        raise HTTPException(status_code=400, detail="Seller already added.")

    link = CustomerSeller(customer_id=current_user.id, seller_id=seller.id)
    db.add(link)
    db.commit()
    return {"message": "Seller added successfully."}


@merchant_router.delete("/remove/{seller_id}")
def remove_seller_from_customer(
    seller_id: int,
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != "customer":
        raise HTTPException(
            status_code=403, detail="Only customers can remove sellers."
        )

    link = (
        db.query(CustomerSeller)
        .filter_by(customer_id=current_user.id, seller_id=seller_id)
        .first()
    )

    if not link:
        raise HTTPException(
            status_code=404, detail="Seller not found in customer list."
        )

    db.delete(link)
    db.commit()
    return {"message": "Seller removed successfully."}


@merchant_router.get("/list")
def list_added_sellers(
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != "customer":
        raise HTTPException(status_code=403, detail="Only customers can view sellers.")

    customer = db.query(User).filter(User.id == current_user.id).first()
    return {"sellers": [seller.to_dict() for seller in customer.sellers]}


@merchant_router.get("/search", response_model=list[MerchantProfileResponse])
async def search_sellers_by_store_name(
    query: str,
    db: AsyncSession = Depends(get_async_session),
):
    result = await db.execute(
        select(MerchantProfile).where(
            MerchantProfile.store_name.ilike(f"%{query}%")
        )
    )
    sellers = result.scalars().all()

    return [
        MerchantProfileResponse(
            merchant_id=s.id,
            store_name=s.store_name,
            address=s.address,
            image_url=s.image_url,
            tags=s.tags,
            earn_coin=s.earn_coin,
            spent_on=s.spent_on,
            reviews_count=0,  # or real count if available
        )
        for s in sellers
    ]

@merchant_router.get("/home", response_model=HomePageResponse)
async def get_home_page(db: AsyncSession = Depends(get_async_session)):
    merchants = await get_home_page_merchants(db)
    return {"status": True, "data": merchants}

@merchant_router.get("/all-merchants", response_model=PaginatedMerchantsResponse)
async def list_merchants(
    db: AsyncSession = Depends(get_async_session),
    page: int = 1,
    per_page: int = 10,
):
    merchants = await list_merchants_paginated(db, page, per_page)
    return {"status": True, "data": merchants}


@merchant_router.get("/shop-page")
async def get_merchant_shop_page(
    merchant_id: int,
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
) -> MerchantProfileResponse:
    stmt = (
        select(MerchantProfile)
        .options(selectinload(MerchantProfile.reviews))
        .where(
            MerchantProfile.merchant_id == merchant_id,
            filter_valid_merchants()
        )
    )
    result = await db.execute(stmt)
    merchant = result.scalars().first()

    if not merchant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Merchant not found")

    wallet_stmt = (
        select(func.coalesce(CustomerWallet.total_coins, 0))
        .where(
            CustomerWallet.customer_id == current_user.id,
            CustomerWallet.merchant_id == merchant_id
        )
    )
    wallet_result = await db.execute(wallet_stmt)
    total_coins = wallet_result.scalar() or 0

    return MerchantProfileResponse(
        store_name=merchant.store_name,
        image_url=merchant.image_url,
        tags=merchant.tags or [],
        earn_coin=merchant.earn_coin or 0,
        reviews_count=len(merchant.reviews),
        merchant_id=merchant.merchant_id,
        address=merchant.address or "",
        spent_on=merchant.spent_on or 0,
        about=merchant.about,
        customer_total_coins=total_coins  or 0
    )
