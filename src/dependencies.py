from fastapi import Cookie, Depends, HTTPException, Header, Response, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.authentication.services import get_user_by_login_identifier
from src.database import get_async_session
from typing import Annotated, Optional
from src.models import User
from jose import jwt, ExpiredSignatureError, JWTError
from src.config import settings


async def get_current_user(
    response: Response,
    authorization: Annotated[str | None, Header(alias="Authorization")],
    db_session: AsyncSession = Depends(get_async_session),
    is_superUser: bool = False,
) -> User:
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing or invalid Authorization header",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        access_token = authorization.split(" ")[1]

        try:
            payload = jwt.decode(
                access_token,
                settings.JWT_ACCESS_SECRET_KEY,
                algorithms=settings.ENCRYPTION_ALGORITHM,
            )

            login_identifier: str = payload.get("sub")

            if not login_identifier:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Could not validate credentials",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            
        except ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired"
            )
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Access Token"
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


async def get_current_superuser_user(
    db_session: AsyncSession = Depends(get_async_session),
    access_token: Annotated[Optional[str], Cookie()] = None,
):
    return await get_current_user(access_token, db_session, is_superuser=True)
