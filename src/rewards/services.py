# src/rewards/services.py

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.models import CustomerWallet, MerchantCoin, MerchantProfile, Reward, User
from src.rewards.schemas import RewardCreate, RewardUpdate
from sqlalchemy import select, and_, func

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

async def get_all_rewards_from_merchant(db: AsyncSession, merchant_id: int, current_user_id: int):
    query = (
        select(
            Reward,
            MerchantProfile.spent_on,
            MerchantProfile.earn_coin,
            MerchantCoin.id,
            MerchantProfile.store_name,
            func.coalesce(CustomerWallet.total_coins, 0).label("total_coins")
        )
        .join(MerchantProfile, Reward.merchant_id == MerchantProfile.merchant_id)
        .join(MerchantCoin, Reward.merchant_id == MerchantCoin.merchant_id)
        .outerjoin(
            CustomerWallet,
            and_(
                CustomerWallet.merchant_id == MerchantProfile.merchant_id,
                CustomerWallet.customer_id == current_user_id
            )
        )
        .where(Reward.is_deleted == False)
        .where(Reward.merchant_id == merchant_id)   # ✅ yahan filter karega
    )

    result = await db.execute(query)
    rows = result.all()

    rewards = []
    for reward_obj, spent_on, earn_coin, merchant_coin_id, store_name, total_coins in rows:
        reward_dict = reward_obj.to_dict()
        reward_dict["spent_on"] = spent_on
        reward_dict["earn_coin"] = earn_coin
        reward_dict["merchant_coin_id"] = merchant_coin_id
        reward_dict["merchant_store_name"] = store_name
        reward_dict["customer_total_coins"] = total_coins
        rewards.append(reward_dict)

    return rewards


async def get_all_rewards(db: AsyncSession, current_user_id: int):
    query = (
        select(
            Reward,
            MerchantProfile.spent_on,
            MerchantProfile.earn_coin,
            MerchantCoin.id,
            MerchantProfile.store_name,
            func.coalesce(CustomerWallet.total_coins, 0).label("total_coins")
        )
        .join(MerchantProfile, Reward.merchant_id == MerchantProfile.merchant_id)
        .join(MerchantCoin, Reward.merchant_id == MerchantCoin.merchant_id)
        .outerjoin(
            CustomerWallet,
            and_(
                CustomerWallet.merchant_id == MerchantProfile.merchant_id,
                CustomerWallet.customer_id == current_user_id
            )
        )
        .where(Reward.is_deleted == False)
    )

    result = await db.execute(query)
    rows = result.all()

    rewards = []
    for reward_obj, spent_on, earn_coin, merchant_coin_id, store_name, total_coins in rows:
        reward_dict = reward_obj.to_dict()
        reward_dict["spent_on"] = spent_on
        reward_dict["earn_coin"] = earn_coin
        reward_dict["merchant_coin_id"] = merchant_coin_id
        reward_dict["merchant_store_name"] = store_name
        reward_dict["customer_total_coins"] = total_coins
        rewards.append(reward_dict)

    return rewards

async def get_reward_by_id(db: AsyncSession, reward_id: int, current_user_id: int):
    query = (
        select(
            Reward,
            MerchantProfile.spent_on,
            MerchantProfile.earn_coin,
            MerchantCoin.id,
            MerchantProfile.store_name,
            func.coalesce(CustomerWallet.total_coins, 0).label("total_coins")
        )
        .join(MerchantProfile, Reward.merchant_id == MerchantProfile.merchant_id)
        .join(MerchantCoin, Reward.merchant_id == MerchantCoin.merchant_id)
        .outerjoin(
            CustomerWallet,
            and_(
                CustomerWallet.merchant_id == MerchantProfile.merchant_id,
                CustomerWallet.customer_id == current_user_id
            )
        )
        .where(Reward.is_deleted == False)
        .where(Reward.id == reward_id)
    )

    result = await db.execute(query)
    row = result.first()

    if not row:
        raise HTTPException(status_code=404, detail="Reward not found")

    reward_obj, spent_on, earn_coin, merchant_coin_id, store_name, total_coins = row

    reward_dict = reward_obj.to_dict()
    reward_dict["spent_on"] = spent_on
    reward_dict["earn_coin"] = earn_coin
    reward_dict["merchant_coin_id"] = merchant_coin_id
    reward_dict["merchant_store_name"] = store_name
    reward_dict["customer_total_coins"] = total_coins

    return reward_dict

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
