from fastapi import (
    APIRouter,
    BackgroundTasks,
    Cookie,
    Depends,
    HTTPException,
    Response,
    status,
)
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

# import redis.asyncio as aioredis
from src.authentication.utils import create_access_token, create_refresh_token
from src.database import get_async_session

# from src.dependencies import get_cache
from src.models import User
from src.registration.schemas import UserRegisterResponseSchema, UserRegisterSchema
from src.registration.services import create_user, get_user_by_email_or_username

# from src.utility.utils import clear_cache_for_all_users


registration_router = APIRouter(tags=["Registration"])


@registration_router.post("/register", summary="Register User")
async def register_user(
    response: Response,
    # background_tasks: BackgroundTasks,
    db_session: AsyncSession = Depends(get_async_session),
    # cache: aioredis.Redis = Depends(get_cache),
    user_schema: UserRegisterSchema = Depends(UserRegisterSchema),
):

    if await get_user_by_email_or_username(db_session, email=user_schema.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with provided credentials already exists",
        )

    try:
        user: User = await create_user(db_session, user_schema)

    except Exception as excinfo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=f"{excinfo}"
        )
    else:
        access_token: str = create_access_token(user_schema.email)
        refresh_token: str = create_refresh_token(user_schema.email)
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
        register_response = UserRegisterResponseSchema.model_validate(user)
        # await clear_cache_for_all_users(cache)
        return register_response
