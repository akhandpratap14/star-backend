from src.registration.router import registration_router
from src.authentication.router import auth_router
from src.wallet.router import wallet_router
from src.merchants.router import merchant_router
from src.bills.router import bill_router
from src.rewards.router import reward_router
from src.redeem.router import redeem_router
from src.transactions.router import transaction_router

routers = [
    registration_router,
    auth_router,
    wallet_router,
    merchant_router,
    bill_router,
    reward_router,
    redeem_router,
    transaction_router,
]
