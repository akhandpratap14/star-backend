from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException,
    Response,
    status,
)
from sqlalchemy.ext.asyncio import AsyncSession
from src.authentication.services import update_user_last_login
from src.authentication.utils import create_access_token
from src.database import get_async_session
from src.models import User
from src.registration.schemas import UserRegisterResponseSchema, UserRegisterSchema
from src.registration.services import create_user, get_user_by_email_or_username

registration_router = APIRouter(tags=["Registration"])

@registration_router.post("/register", summary="Register User")
async def register_user(
    background_tasks: BackgroundTasks,
    db_session: AsyncSession = Depends(get_async_session),
    user_schema: UserRegisterSchema = Depends(UserRegisterSchema),
):
    if await get_user_by_email_or_username(db_session, email=user_schema.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with provided credentials already exists",
        )

    try:

        user: User = await create_user(db_session, user_schema)
        await db_session.commit()   

        token: str = create_access_token(user_schema.email)

        # background_tasks.add_task(update_user_last_login, user=user)

        user_data = {
            **user.__dict__,
            "token": token,
        }
        return UserRegisterResponseSchema(**user_data)

    except Exception as excinfo:
        await db_session.rollback() 
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{excinfo}",
        )


