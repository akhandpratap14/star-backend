# schemas.py
from pydantic import BaseModel
from typing import Optional
from src.models import RedeemRequestStatus


class RedeemRequestCreate(BaseModel):
    merchant_id: int
    redeem_amount: int


class RedeemRequestUpdate(BaseModel):
    redeem_amount: Optional[int] = None
    status: Optional[RedeemRequestStatus] = None


class RedeemRequestResponse(BaseModel):
    id: int
    merchant_id: int
    customer_id: int
    redeem_amount: int
    status: RedeemRequestStatus

    class Config:
        from_attributes = True
