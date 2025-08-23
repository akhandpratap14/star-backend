import asyncio
from src.database import async_session_maker
from src.admin.models import AdminUser
from passlib.context import CryptContext

password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_hashed_password(password: str) -> str:
    return password_context.hash(password)

async def admin_users():
    async with async_session_maker() as session:
        admins = [
            AdminUser(
                name="Harmandeep Singh",
                email="bravesimran@gmail.com",
                username="harmandeep",
                password=get_hashed_password("harmandeep1!"),
            ),
            AdminUser(
                name="Gurpreet Singh Thind",
                email="gurpreet.thind32@gmail.com",
                username="gurpreet",
                password=get_hashed_password("gurpreet1!"),
            ),
            AdminUser(
                name="Akhand Pratap Rai",
                email="akhandpratap892@gmail.com",
                username="akhandprataprai",
                password=get_hashed_password("Icnmkeftre2@"),
            ),
        ]

        session.add_all(admins)
        await session.commit()
        print("admin users added ✅")


if __name__ == "__main__":
    asyncio.run(admin_users())
