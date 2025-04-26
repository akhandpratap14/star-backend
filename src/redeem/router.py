from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.redeem.services import create_redeem_request, update_redeem_request
from src.redeem.schemas import (
    RedeemRequestCreate,
    RedeemRequestResponse,
    RedeemRequestUpdate,
)
from src.database import get_async_session
from src.models import User
from src.dependencies import get_current_user

redeem_router = APIRouter(prefix="/redeem-requests", tags=["Redeem Requests"])


@redeem_router.post("/", response_model=RedeemRequestResponse)
async def create_redeem(
    redeem_data: RedeemRequestCreate,
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
):
    try:
        res = await create_redeem_request(db, redeem_data, current_user)
        return res
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@redeem_router.patch("/{redeem_id}", response_model=RedeemRequestResponse)
async def update_redeem(
    redeem_id: int,
    redeem_data: RedeemRequestUpdate,
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
):
    try:
        res = await update_redeem_request(db, redeem_id, redeem_data, current_user)
        return res
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
