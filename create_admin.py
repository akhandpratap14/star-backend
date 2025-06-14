import asyncio
from src.database import async_session_maker
from src.admin.models import AdminUser  # adjust import path if needed


async def add_dummy_admin_users():
    async with async_session_maker() as session:
        admins = [
            AdminUser(
                name="Admin One",
                email="admin1@example.com",
                username="admin1",
                password="hashedpassword1",  # Ideally hashed
            ),
            AdminUser(
                name="Admin Two",
                email="admin2@example.com",
                username="admin2",
                password="hashedpassword2",
            ),
            AdminUser(
                name="Admin Three",
                email="admin3@example.com",
                username="admin3",
                password="hashedpassword3",
            ),
        ]

        session.add_all(admins)
        await session.commit()
        print("Dummy admin users added ✅")


if __name__ == "__main__":
    asyncio.run(add_dummy_admin_users())
