from sqlalchemy import select
from src.models import CustomerWallet, MerchantCoin, MerchantProfile, User
from sqlalchemy.ext.asyncio import AsyncSession

from src.wallet.schemas import WalletResponseSchema


async def get_current_user_wallet(db_session: AsyncSession, user: User):
    query = (
        select(CustomerWallet, MerchantCoin, MerchantProfile)
        .join(MerchantCoin, CustomerWallet.merchant_id == MerchantCoin.merchant_id)
        .join(
            MerchantProfile, CustomerWallet.merchant_id == MerchantProfile.merchant_id
        )
        .where(CustomerWallet.customer_id == user.id)
    )
    result = await db_session.execute(query)
    records = result.all()
    return [
        WalletResponseSchema(
            id=wallet.id,
            merchant_id=wallet.merchant_id,
            store_name=profile.store_name,
            total_coins=wallet.total_coins,
            coin_name=coin.coin_name,
            symbol=coin.symbol,
            coin_image=coin.image,
        )
        for wallet, coin, profile in records
    ]
