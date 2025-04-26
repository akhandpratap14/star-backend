# schemas.py
from pydantic import BaseModel
from typing import Optional
from src.models import RedeemRequestStatus


class RedeemRequestCreate(BaseModel):
    merchant_id: int
    redeem_amount: int
    merchant_coin_id: int
    description: Optional[str] = None


class RedeemRequestUpdate(BaseModel):
    redeem_amount: Optional[int] = None
    status: Optional[RedeemRequestStatus] = None


class RedeemRequestResponse(BaseModel):
    id: int
    redeem_amount: int
    status: RedeemRequestStatus

    class Config:
        from_attributes = True
