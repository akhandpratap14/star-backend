
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import timedelta
from typing import Annotated
from src.authentication.schemas import UserLoginResponseSchema, UserResponseSchema
from src.authentication.services import (
    authenticate_user,
    get_user_by_login_identifier,
    update_user_last_login,
)
from src.authentication.utils import create_access_token
from src.dependencies import get_current_user
from src.database import get_async_session
from fastapi.security import OAuth2PasswordRequestForm
from src.models import User
from fastapi import (
    APIRouter,
    BackgroundTasks,
    Cookie,
    Depends,
    File,
    HTTPException,
    Response,
    UploadFile,
    status,
)
from src.config import settings
from src.utility.aws import delete_s3_file, upload_user_image

auth_router = APIRouter(tags=["Authentication"])


@auth_router.post(
    "/login",
    summary="Create access and refresh tokens for a user",
)
async def login(
    background_tasks: BackgroundTasks,
    db_session: AsyncSession = Depends(get_async_session),
    form_data: OAuth2PasswordRequestForm = Depends(),
):

    user_info, password = form_data.username.lower(), form_data.password

    user: User | None = await authenticate_user(
        db_session=db_session, user_info=user_info, password=password
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect email/username or password",
        )

    token: str = create_access_token(user_info)

    # background_tasks.add_task(update_user_last_login, db_session, user=user)

    user_data = {
        **user.__dict__,
        "token": token,
    }

    return UserLoginResponseSchema(**user_data)


@auth_router.get("/user", response_model=UserResponseSchema, summary="User information")
async def user_info(current_user: User = Depends(get_current_user)):
    try:
        return current_user 
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc)
        )
    
@auth_router.post(
    "/user/upload-image",
    summary="Upload user profile image",
)
async def upload_user_image_api(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db_session: AsyncSession = Depends(get_async_session),
):
    image_url: str | None = None

    try:
        image_url = await upload_user_image(current_user.id, file)

        current_user.user_image = image_url
        db_session.add(current_user)
        await db_session.commit()
        await db_session.refresh(current_user)

        return {
            "message": "Done",
            "user_id": current_user.id,
            "user_image": current_user.user_image,
        }

    except Exception as exc:

        await db_session.rollback()

        if image_url:
            try:
                await delete_s3_file(image_url)
            except Exception as s3_exc:
                print(f"Failed to delete uploaded image from S3: {s3_exc}")

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        )




