from fastapi import APIRouter
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    status,
)
from sqlalchemy.ext.asyncio import AsyncSession
from src.database import get_async_session
from src.models import User
from src.dependencies import get_cache, get_current_user
import redis.asyncio as aioredis

from src.wallet.services import get_current_user_wallet

wallet_router = APIRouter(tags=["Wallet"])


@wallet_router.get("/wallet", summary="Wallet Coins")
async def user_wallet(
    current_user: User = Depends(get_current_user),
    db_session: AsyncSession = Depends(get_async_session),
):
    try:
        wallet = await get_current_user_wallet(db_session, current_user)
        return wallet
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
