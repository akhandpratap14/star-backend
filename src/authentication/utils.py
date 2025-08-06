from datetime import datetime, timedelta
from typing import Any

from jose import jwt

from src.config import settings


def create_access_token(subject: str | Any) -> str:

    to_encode = {"sub": str(subject)}
    encoded_jwt = jwt.encode(
        to_encode, settings.JWT_ACCESS_SECRET_KEY, settings.ENCRYPTION_ALGORITHM
    )
    return encoded_jwt

