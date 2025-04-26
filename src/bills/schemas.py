from datetime import datetime
from pydantic import BaseModel, HttpUrl, Field
from typing import Optional
from enum import Enum


class BillStatus(str, Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class BillCreate(BaseModel):
    merchant_id: int = Field(..., gt=0)
    merchant_coin_id: int
    bill_image: str
    description: Optional[str] = None
    bill_amount: int


class BillUpdate(BaseModel):
    status: BillStatus


class BillResponse(BillCreate):
    id: int
    status: BillStatus
    updated_at: datetime

    class Config:
        from_attributes = True
