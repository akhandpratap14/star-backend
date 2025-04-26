# src/rewards/services.py

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.models import Reward, User
from src.rewards.schemas import RewardCreate, RewardUpdate


async def create_reward(
    db: AsyncSession, reward_data: RewardCreate, current_user: User
) -> Reward:
    reward = Reward(
        merchant_id=current_user.id,
        description=reward_data.description,
        required_coins=reward_data.required_coins,
        url=None,
    )
    db.add(reward)
    await db.commit()
    await db.refresh(reward)
    return reward


async def get_all_rewards(db: AsyncSession, merchant_id: int):
    query = select(Reward).where(Reward.merchant_id == merchant_id)

    result = await db.execute(query)
    return result.scalars().all()


async def update_reward(
    db: AsyncSession, reward_id: int, reward_data: RewardUpdate, current_user: User
):
    result = await db.execute(select(Reward).where(Reward.id == reward_id))
    reward = result.scalar_one_or_none()

    if not reward:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Reward not found"
        )

    for attr, value in reward_data.model_dump(exclude_unset=True).items():
        setattr(reward, attr, value)

    await db.commit()
    await db.refresh(reward)
    return reward


async def delete_reward(db: AsyncSession, reward_id: int):
    result = await db.execute(select(Reward).where(Reward.id == reward_id))
    reward = result.scalar_one_or_none()

    if not reward:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Reward not found"
        )

    await db.delete(reward)
    await db.commit()
    return {"message": "Reward deleted successfully"}
