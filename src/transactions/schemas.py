from pydantic import BaseModel
from typing import Optional


class TransactionOutForCustomer(BaseModel):
    id: int
    merchant_id: int
    coins_redeemed: int
    coins_earned: int
    item_offer: str
    bill_id: Optional[int]
    redeem_request_id: Optional[int]

    class Config:
        from_attribute = True
