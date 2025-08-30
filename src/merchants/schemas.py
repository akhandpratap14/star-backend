from pydantic import BaseModel
from typing import Optional


class MerchantCoinResponse(BaseModel):
    coin_id: int
    coin_name: str
    coin_symbol: str
    image: Optional[str] = None

    class Config:
        from_attributes = True


class CustomerWalletResponse(BaseModel):
    total_coins: int

    class Config:
        from_attributes = True


class AddSellerRequest(BaseModel):
    seller_id: int


class MerchantProfileResponse(BaseModel):
    store_name: str
    image_url: Optional[str]
    tags: list[str]
    earn_coin: int
    reviews_count: int
    merchant_id: int
    address: Optional[str] = None
    spent_on: Optional[int] = None
    about: Optional[str] = None
    customer_total_coins: Optional[int] = 0
    class Config:
        from_attributes = True


class HomePageResponse(BaseModel):
    status: bool
    data: list[MerchantProfileResponse]

class PaginatedMerchantsResponse(BaseModel):
    status: bool
    data: list[MerchantProfileResponse]
