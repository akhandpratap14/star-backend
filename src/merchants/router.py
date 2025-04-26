from io import BytesIO
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from src.merchants.services import create_qr_code, get_user_with_merchant_profile
from src.models import User
from src.database import get_async_session
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from src.dependencies import get_current_user

merchant_router = APIRouter(tags=["Merchnat"])


@merchant_router.get("/merchant-qr", summary="QR Code")
async def merchant_qr(
    current_user: User = Depends(get_current_user),
    db_session: AsyncSession = Depends(get_async_session),
):
    try:
        merchant = await get_user_with_merchant_profile(current_user.id, db_session)
        result = await create_qr_code(merchant)
        qrCode = result["qr_code"]
        return StreamingResponse(
            qrCode,
            media_type="image/png",
            headers={"Content-Disposition": f"attachment; filename=qr.png"},
        )
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
