from enum import Enum
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.models import User
from src.dependencies import get_async_session, get_current_user
from src.transactions.schemas import TransactionOutForCustomer
from src.transactions.services import (
    get_all_transactions,
    get_transactions_by_merchant_id_for_customer,
)


transaction_router = APIRouter(prefix="/transactions", tags=["Transactions"])

class FilterBy(str, Enum):
    all = "all"
    spent = "spent"
    earning = "earning"
    
@transaction_router.get("/", response_model=List[TransactionOutForCustomer])
async def show_transactions(
    filter_by: FilterBy = Query(FilterBy.all),
    db: AsyncSession = Depends(get_async_session),
    current_user=Depends(get_current_user),
):
    try:
        res = await get_all_transactions(db, current_user, filter_by)
        return res
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@transaction_router.get(
    "/merchant/{merchant_id}",
    response_model=List[TransactionOutForCustomer],
)
async def get_transactions_for_merchant(
    merchant_id: int,
    db: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_user),
):
    return await get_transactions_by_merchant_id_for_customer(
        db, current_user, merchant_id
    )
