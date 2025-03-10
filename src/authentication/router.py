import logging
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from typing import Annotated
from fastapi_limiter.depends import RateLimiter
from authentication.schemas import UserLoginResponseSchema
from authentication.services import authenticate_user, update_user_last_login
from authentication.utils import create_access_token, create_refresh_token
from src.database import get_async_session
from fastapi.security import OAuth2PasswordRequestForm
from src.models import User
import jwt
from fastapi import (
    APIRouter,
    BackgroundTasks,
    Cookie,
    Depends,
    HTTPException,
    Response,
    status,
)

auth_router = APIRouter(tags=["Authentication"])

auth_router.post(
    "/login",
    dependencies=[
        Depends(RateLimiter(times=50, hours=24)),
        Depends(RateLimiter(times=10, minutes=1)),
    ],
    summary="Create access and refresh tokens for a user",
)


async def login(
    response: Response,
    background_tasks: BackgroundTasks,
    db_session: AsyncSession = Depends(get_async_session),
    form_data: OAuth2PasswordRequestForm = Depends(),
):
    user_info, password = form_data.email, form_data.password

    user: User | None = await authenticate_user(
        db_session=db_session, user_info=user_info, password=password
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect email/username or password",
        )

    # create token based on login identifier instead of static username/email
    access_token: str = create_access_token(user_info)
    refresh_token: str = create_refresh_token(user_info)

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        samesite="none",
        secure=True,
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        samesite="none",
        secure=True,
    )

    # update last login date
    background_tasks.add_task(update_user_last_login, db_session, user=user)

    login_response = UserLoginResponseSchema.model_validate(user)
    return login_response
