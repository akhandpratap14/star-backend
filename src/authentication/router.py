import logging

from datetime import datetime, timedelta
from typing import Annotated
from fastapi_limiter.depends import RateLimiter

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
