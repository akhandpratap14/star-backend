from fastapi import Cookie, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.authentication.services import get_user_by_login_identifier
from src.database import get_async_session, redis_pool
from typing import Annotated, Optional
from src.models import User
import jwt
from src.config import settings
import redis.asyncio as aioredis


async def get_current_user(
    response: Response,
    access_token: Annotated[str | None, Cookie()],
    db_session: AsyncSession = Depends(get_async_session),
    is_superUser: bool = False,
) -> User:
    try:

        # Check Acccess Token
        if not access_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        # Decode jwt
        payload = jwt.decode(
            access_token,
            settings.JWT_ACCESS_SECRET_KEY,
            algorithms=settings.ENCRYPTION_ALGORITHM,
        )

        # Extract Info decoded payload
        login_identifier: str = payload.get("sub")

        # Error handled if login_identifier not present
        if not login_identifier:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
    except jwt.ExpiredSignatureError:
        response.delete_cookie(
            key="access_token", secure=True, httponly=True, samesite="none"
        )
        response.delete_cookie(
            key="refresh_token", secure=True, httponly=True, samesite="none"
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired"
        )
    except jwt.InvalidTokenError:
        response.delete_cookie(
            key="access_token", secure=True, httponly=True, samesite="none"
        )
        response.delete_cookie(
            key="refresh_token", secure=True, httponly=True, samesite="none"
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Access Token"
        )
    except jwt.PyJWTError:
        response.delete_cookie(
            key="access_token", secure=True, httponly=True, samesite="none"
        )
        response.delete_cookie(
            key="refresh_token", secure=True, httponly=True, samesite="none"
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user: User | None = await get_user_by_login_identifier(
        db_session, user_info=login_identifier
    )

    if not user or user.is_deleted:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User is not active or does not exist",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if is_superUser and not user.is_superUser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have the necessary permissions to perform this action.",
        )

    return user


async def get_cache_setting():
    return settings.REDIS_CACHE_ENABLED


async def get_cache() -> aioredis.Redis:
    return aioredis.Redis(connection_pool=redis_pool)


async def get_current_superuser_user(
    db_session: AsyncSession = Depends(get_async_session),
    access_token: Annotated[Optional[str], Cookie()] = None,
):
    return await get_current_user(access_token, db_session, is_superuser=True)
