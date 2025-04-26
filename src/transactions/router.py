from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.dependencies import get_async_session, get_current_user
from src.transactions.schemas import TransactionOutForCustomer
from src.transactions.services import get_all_transactions


transaction_router = APIRouter(prefix="/transactions", tags=["Transactions"])


@transaction_router.get("/", response_model=List[TransactionOutForCustomer])
async def show_transactions(
    filter_by: Optional[str] = Query(None, enum=["bill", "redeem"]),
    db: AsyncSession = Depends(get_async_session),
    current_user=Depends(get_current_user),
):
    try:
        res = await get_all_transactions(db, filter_by, current_user)
        return res
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
