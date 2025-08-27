# src/rewards/schemas.py

from pydantic import BaseModel, HttpUrl
from typing import Optional


class RewardCreate(BaseModel):
    rewards_name: str
    description: Optional[str] = None
    required_coins: int
    url: Optional[HttpUrl] = None


class RewardUpdate(BaseModel):
    rewards_name: Optional[str] = None
    description: Optional[str] = None
    required_coins: Optional[int] = None
    url: Optional[HttpUrl] = None


class RewardResponse(RewardCreate):
    id: int
    image: Optional[str] = None 
    spent_on: int
    earn_coin: int
    merchant_coin_id: int
    merchant_id: int

    class Config:
        from_attribute = True
