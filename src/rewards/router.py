# src/rewards/routes.py

from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import User
from src.dependencies import get_async_session, get_current_user
from src.rewards import services
from src.rewards.schemas import RewardCreate, RewardUpdate, RewardResponse

reward_router = APIRouter(tags=["Rewards"])


@reward_router.post("/rewards", response_model=RewardResponse)
async def create_reward(
    reward_data: RewardCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session),
):
    try:
        reward = await services.create_reward(db, reward_data, current_user)
        return reward
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@reward_router.get("/rewards/{merchant_id}/merchants", response_model=List[RewardResponse])
async def list_rewards_from_merchant(
    merchant_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session),
):
    try:
        all_rewards = await services.get_all_rewards_from_merchant(db, merchant_id, current_user.id)
        return all_rewards
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    
@reward_router.get("/rewards/{reward_id}")
async def get_reward_by_id_endpoint(
    reward_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session),
):
    try:
        reward = await services.get_reward_by_id(db, reward_id, current_user.id)
        return reward
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    
@reward_router.get("/rewards")
async def list_rewards_from_merchant(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session),
):
    try:
        all_rewards = await services.get_all_rewards(db, current_user.id)
        return all_rewards
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@reward_router.put("/rewards/{reward_id}", response_model=RewardResponse)
async def update_reward(
    reward_id: int,
    reward_data: RewardUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session),
):
    try:
        all_rewards = await services.update_reward(
            db, reward_id, reward_data, current_user
        )
        return all_rewards
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@reward_router.delete("/rewards/{reward_id}")
async def delete_reward(
    reward_id: int,
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
):
    try:
        res = await services.delete_reward(db, reward_id)
        return res
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
