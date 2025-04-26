from typing import Optional
from pydantic import BaseModel


class WalletResponseSchema(BaseModel):
    id: int
    merchant_id: int
    store_name: str
    total_coins: int
    coin_name: str
    symbol: str
    coin_image: Optional[str] = None

    class Config:
        from_attributes = True
