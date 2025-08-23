from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from src.dependencies import get_current_user
from src.database import get_async_session
from src.models import User
from src.bills import services
from src.bills.schemas import BillUpdate, BillResponse
from src.utility.aws import upload_bill_image

bill_router = APIRouter(tags=["Bills"])

@bill_router.post("/bills", response_model=BillResponse, summary="Create a bill")
async def create_bill(
    merchant_id: int = Form(...),
    bill_amount: int = Form(...),
    bill_image: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session),
):
    try:
        s3_url = await upload_bill_image(current_user.id, bill_image)

        bill_data = {
            "merchant_id": merchant_id,
            "bill_amount": bill_amount,
            "bill_image": s3_url,
        }

        bill = await services.create_bill(db, bill_data, current_user)

        return bill

    except Exception as exc:
        await db.rollback() 
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))



@bill_router.get("/bills", response_model=List[BillResponse], summary="List bills")
async def list_bills(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session),
):
    try:
        return await services.get_all_bills(db, current_user)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@bill_router.put(
    "/bills/{bill_id}", response_model=BillResponse, summary="Update a bill"
)
async def update_bill(
    bill_id: int,
    bill_data: BillUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session),
):
    try:
        return await services.update_bill(db, bill_id, bill_data, current_user)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@bill_router.get(
    "/bills/{bill_id}", response_model=BillResponse, summary="Get bill by ID"
)
async def get_bill_by_id(
    bill_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_session),
):
    try:
        return await services.get_bill_by_id(db, bill_id, current_user)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
