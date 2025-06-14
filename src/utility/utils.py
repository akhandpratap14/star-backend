from passlib.context import CryptContext

# import redis.asyncio as aioredis
import uuid
import time

password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_context.verify(plain_password, hashed_password)


def get_hashed_password(password: str) -> str:
    return password_context.hash(password)


# async def clear_cache_for_all_users(cache: aioredis.Redis):
#     keys_found = cache.scan_iter(match="*all_users")
#     async for key in keys_found:
#         await cache.delete(key)


def generate_transaction_reference() -> str:
    timestamp = str(int(time.time() * 1000))[-6:]
    unique_part = uuid.uuid4().hex[:4].upper()
    return f"TRX{timestamp}{unique_part}"
