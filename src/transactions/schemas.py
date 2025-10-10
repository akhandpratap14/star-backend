from datetime import datetime
from pydantic import BaseModel
from typing import Optional


class TransactionOutForCustomer(BaseModel):
    id: int
    description: Optional[str] = None
    coins_redeemed: int
    coins_earned: int
    coin_name: Optional[str] = None 
    coin_symbol: Optional[str] = None
    updated_at: datetime
    status: str
    tag: str
    transaction_reference: str
    reward_image: Optional[str] = None
    reward_name: Optional[str] = None
    bill_amount: int | None = None

    class Config:
        from_attribute = True
