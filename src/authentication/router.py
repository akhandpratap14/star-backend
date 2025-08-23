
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
from src.config import settings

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


@auth_router.get("/refresh", summary="Refresh the acces token through refresh toke")
async def get_new_access_token_from_refresh_token(
    refresh_token: Annotated[str, Cookie()],
    response: Response,
    db_session: AsyncSession = Depends(get_async_session),
):
    try:
        payload = jwt.decode(
            refresh_token,
            settings.JWT_REFRESH_SECRET_KEY,
            algorithms=[settings.ENCRYPTION_ALGORITHM],
        )
        user_info: str = payload.get("sub")
        if not user_info:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired"
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Access Token"
        )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user: User | None = await get_user_by_login_identifier(
        db_session, user_info=user_info
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if user.is_deleted:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User is not active",
            headers={"WWW-Authenticate": "Bearer"},
        )

    new_access_token = create_access_token(
        subject=user_info,
        expires_delta=timedelta(minutes=settings.NEW_ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    response.set_cookie(
        key="access_token",
        value=new_access_token,
        httponly=True,
        samesite="none",
        secure=True,
    )

    return "Access token has been successfully refreshed"
