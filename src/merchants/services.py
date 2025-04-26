from io import BytesIO
import qrcode
from src.models import User
from src.config import settings
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload


async def create_qr_code(user: User):
    link = f"{settings.APP_BASE_URL}/merchnat?id={user.id}&mm={user.merchant_profile.store_name}"
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(link)
    qr.make(fit=True)
    img = qr.make_image(fill="black", back_color="white")

    img_io = BytesIO()
    img.save(img_io, "PNG")
    img_io.seek(0)

    return {
        "qr_code": img_io,
    }


async def get_user_with_merchant_profile(user_id: int, db: AsyncSession):
    result = await db.execute(
        select(User)
        .options(selectinload(User.merchant_profile))
        .where(User.id == user_id)
    )
    return result.scalar_one_or_none()
