import asyncio
from datetime import datetime

import time
from uuid import uuid4
import uuid
from src.database import async_session_maker
from src.models import (
    CustomerWallet,
    MerchantCoin,
    MerchantProfile,
    User,
    Reward,
)  # or Seller if you have a separate class


# async def add_dummy_sellers():
#     async with async_session_maker() as session:
#         sellers = [
#             User(
#                 uuid=uuid4(),
#                 first_name="Alice",
#                 last_name="Smith",
#                 username="alice_seller",
#                 email="alice@example.com",
#                 mobile_number="9998887771",
#                 password="hashedpassword1",
#                 last_login=datetime.utcnow(),
#                 is_superuser=False,
#                 user_image=None,
#                 type="seller",
#             ),
#             User(
#                 uuid=uuid4(),
#                 first_name="Bob",
#                 last_name="Johnson",
#                 username="bobby",
#                 email="bob@example.com",
#                 mobile_number="9998887772",
#                 password="hashedpassword2",
#                 last_login=datetime.utcnow(),
#                 is_superuser=False,
#                 user_image=None,
#                 type="seller",
#             ),
#             User(
#                 uuid=uuid4(),
#                 first_name="Charlie",
#                 last_name="Brown",
#                 username="charlie_b",
#                 email="charlie@example.com",
#                 mobile_number="9998887773",
#                 password="hashedpassword3",
#                 last_login=datetime.utcnow(),
#                 is_superuser=False,
#                 user_image=None,
#                 type="seller",
#             ),
#             User(
#                 uuid=uuid4(),
#                 first_name="Diana",
#                 last_name="Prince",
#                 username="diana123",
#                 email="diana@example.com",
#                 mobile_number="9998887774",
#                 password="hashedpassword4",
#                 last_login=datetime.utcnow(),
#                 is_superuser=False,
#                 user_image=None,
#                 type="seller",
#             ),
#         ]

#         session.add_all(sellers)
#         await session.commit()
#         print("Dummy sellers added ✅")


# async def add_dummy_merchant_details():
#     async with async_session_maker() as session:
# merchant_profiles = [
#     MerchantProfile(merchant_id=4, store_name="Alice’s Apparel"),
#     MerchantProfile(merchant_id=5, store_name="Bob's Burgers"),
#     MerchantProfile(merchant_id=6, store_name="Charlie's Chocolates"),
#     MerchantProfile(merchant_id=7, store_name="Diana's Decor"),
# ]

# merchant_coins = [
#     MerchantCoin(
#         merchant_id=4, coin_name="APPAREL-COIN", symbol="APC", image=None
#     ),
#     MerchantCoin(
#         merchant_id=5, coin_name="BURGER-COIN", symbol="BGC", image=None
#     ),
#     MerchantCoin(
#         merchant_id=6, coin_name="CHOCO-COIN", symbol="CHC", image=None
#     ),
#     MerchantCoin(
#         merchant_id=7, coin_name="DECOR-COIN", symbol="DNC", image=None
#     ),
# ]

# customer_wallets = [
#     CustomerWallet(customer_id=3, merchant_id=4, total_coins=120),
#     CustomerWallet(customer_id=3, merchant_id=5, total_coins=300),
#     CustomerWallet(customer_id=3, merchant_id=6, total_coins=80),
#     CustomerWallet(customer_id=3, merchant_id=7, total_coins=50),
# ]

# session.add_all(merchant_profiles + merchant_coins)
# session.add_all(customer_wallets)
# await session.commit()
# print("Dummy merchant profiles and coins added ✅")


async def add_dummy_merchant_details():
    async with async_session_maker() as session:
        rewards = [
            # Merchant ID 1 (additional)
            Reward(
                merchant_id=1,
                rewards_name="Welcome Gift",
                description="First time shopper bonus",
                required_coins=20,
                url=None,
            ),
            Reward(
                merchant_id=1,
                rewards_name="Free Mug",
                description="Branded coffee mug",
                required_coins=100,
                url=None,
            ),
            Reward(
                merchant_id=1,
                rewards_name="₹50 Off Coupon",
                description="Use this discount at checkout",
                required_coins=40,
                url=None,
            ),
            # Merchant ID 4
            Reward(
                merchant_id=4,
                rewards_name="10% Off Coupon",
                description="Get 10% off on your next purchase",
                required_coins=50,
                url=None,
            ),
            Reward(
                merchant_id=4,
                rewards_name="Free Scarf",
                description="Stylish winter scarf",
                required_coins=120,
                url=None,
            ),
            Reward(
                merchant_id=4,
                rewards_name="Gift Card - ₹100",
                description="Use this card on any item",
                required_coins=200,
                url=None,
            ),
            # Merchant ID 5
            Reward(
                merchant_id=5,
                rewards_name="Free Fries",
                description="One portion of crispy fries",
                required_coins=30,
                url=None,
            ),
            Reward(
                merchant_id=5,
                rewards_name="Combo Meal Voucher",
                description="Burger + Fries + Coke",
                required_coins=150,
                url=None,
            ),
            Reward(
                merchant_id=5,
                rewards_name="Free Burger",
                description="Any regular burger",
                required_coins=100,
                url=None,
            ),
            # Merchant ID 6
            Reward(
                merchant_id=6,
                rewards_name="Chocolate Box",
                description="Assorted dark and milk chocolates",
                required_coins=80,
                url=None,
            ),
            Reward(
                merchant_id=6,
                rewards_name="Free Chocolate Shake",
                description="Rich Belgian shake",
                required_coins=70,
                url=None,
            ),
            Reward(
                merchant_id=6,
                rewards_name="Birthday Pack",
                description="Cake + Chocolates + Candles",
                required_coins=250,
                url=None,
            ),
            # Merchant ID 7
            Reward(
                merchant_id=7,
                rewards_name="Decorative Lamp",
                description="Handcrafted table lamp",
                required_coins=180,
                url=None,
            ),
            Reward(
                merchant_id=7,
                rewards_name="Wall Art",
                description="Canvas wall painting",
                required_coins=300,
                url=None,
            ),
            Reward(
                merchant_id=7,
                rewards_name="Cushion Set",
                description="Pair of designer cushions",
                required_coins=90,
                url=None,
            ),
        ]

        session.add_all(rewards)
        await session.commit()
        print("Dummy rewards added ✅")


def generate_transaction_reference() -> str:
    timestamp = str(int(time.time() * 1000))[-6:]
    unique_part = uuid.uuid4().hex[:4].upper()
    return f"TRX{timestamp}{unique_part}"


# Run the function
if __name__ == "__main__":
    asyncio.run(generate_transaction_reference())
