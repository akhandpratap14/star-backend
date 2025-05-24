from pydantic import BaseModel
from typing import Optional


class MerchantCoinResponse(BaseModel):
    coin_id: int
    coin_name: str
    coin_symbol: str
    image: Optional[str] = None

    class Config:
        orm_mode = True


class CustomerWalletResponse(BaseModel):
    total_coins: int

    class Config:
        orm_mode = True


class AddSellerRequest(BaseModel):
    seller_id: int


class MerchantProfileResponse(BaseModel):
    id: int
    store_name: str
    merchant_coin: MerchantCoinResponse
    customer_wallet: CustomerWalletResponse

    class Config:
        orm_mode = True
