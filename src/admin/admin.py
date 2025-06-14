from fastapi import Request
from sqladmin import ModelView

from src.models import (
    Bill,
    Customer,
    MerchantCoin,
    MerchantProfile,
    RedeemRequest,
    Reward,
    Seller,
    User,
    Transaction,
)


class UserAdmin(ModelView, model=User):
    icon = "fa-solid fa-user"
    column_list = [
        User.id,
        User.email,
        User.first_name,
        User.last_name,
        User.username,
        User.uuid,
        User.user_image,
        User.mobile_number,
        User.type,
        User.is_deleted,
        User.created_at,
    ]

    form_columns = [
        User.email,
        User.first_name,
        User.last_name,
        User.username,
        User.user_image,
        User.mobile_number,
        User.type,
        User.is_deleted,
    ]

    column_details_exclude_list = ["password", "merchant_profile"]
    # form_excluded_columns = ["password"]


class SellerAdmin(ModelView, model=Seller):
    icon = "fa-solid fa-store"
    name = "Seller"
    name_plural = "Sellers"
    category = "Accounts"

    column_list = [
        Seller.id,
        Seller.email,
        Seller.first_name,
        Seller.last_name,
        Seller.username,
        Seller.mobile_number,
        Seller.type,
        Seller.created_at,
    ]

    form_columns = [
        Seller.email,
        Seller.first_name,
        Seller.last_name,
        Seller.username,
        Seller.mobile_number,
        Seller.type,
    ]

    column_details_exclude_list = ["password", "merchant_profile"]
    # form_excluded_columns = ["password"]

    # Optional filtering to only show sellers
    def get_query(self, request):
        return super().get_query(request).where(Seller.type == "seller")

    def get_count_query(self, request):
        return super().get_count_query(request).where(Seller.type == "seller")


class TransactionAdmin(ModelView, model=Transaction):
    icon = "fa-solid fa-exchange-alt"
    name = "Transaction"
    name_plural = "Transactions"
    category = "Finance"
    column_list = [
        Transaction.id,
        Transaction.customer_id,
        Transaction.merchant_id,
        Transaction.merchant_coin_id,
        Transaction.coins_redeemed,
        Transaction.coins_earned,
        Transaction.description,
        Transaction.tag,
        Transaction.transaction_reference,
        Transaction.bill_id,
        Transaction.redeem_request_id,
    ]

    form_columns = [
        Transaction.customer_id,
        Transaction.merchant_id,
        Transaction.merchant_coin_id,
        Transaction.coins_redeemed,
        Transaction.coins_earned,
        Transaction.description,
        Transaction.tag,
        Transaction.transaction_reference,
        Transaction.bill_id,
        Transaction.redeem_request_id,
    ]

    column_details_exclude_list = ["bill", "merchant_coin"]


class RewardAdmin(ModelView, model=Reward):
    icon = "fa-solid fa-gift"
    name = "Reward"
    name_plural = "Rewards"
    category = "Rewards"

    column_list = [
        "id",
        "merchant_id",
        "rewards_name",
        "description",
        "required_coins",
        "url",
    ]

    form_columns = [
        "merchant_id",
        "rewards_name",
        "description",
        "required_coins",
        "url",
    ]


class RedeemRequestAdmin(ModelView, model=RedeemRequest):
    icon = "fa-solid fa-hand-holding-usd"
    name = "Redeem Request"
    name_plural = "Redeem Requests"
    category = "Rewards"

    column_list = [
        "id",
        "merchant_id",
        "customer_id",
        "redeem_amount",
        "status",
    ]

    form_columns = [
        "merchant_id",
        "customer_id",
        "redeem_amount",
        "status",
    ]


class BillAdmin(ModelView, model=Bill):
    icon = "fa-solid fa-file-invoice-dollar"
    name = "Bill"
    name_plural = "Bills"
    category = "Rewards"

    column_list = [
        "id",
        "customer_id",
        "merchant_id",
        "bill_image",
        "bill_amount",
        "status",
        "updated_at",
    ]

    form_columns = [
        "customer_id",
        "merchant_id",
        "bill_image",
        "bill_amount",
        "status",
    ]


class MerchantProfileAdmin(ModelView, model=MerchantProfile):
    icon = "fa-solid fa-id-badge"
    name = "Merchant Profile"
    name_plural = "Merchant Profiles"
    category = "Merchant"

    column_list = [
        "id",
        "merchant_id",
        "store_name",
    ]

    form_columns = [
        "merchant_id",
        "store_name",
    ]


class MerchantCoinAdmin(ModelView, model=MerchantCoin):
    icon = "fa-solid fa-coins"
    name = "Merchant Coin"
    name_plural = "Merchant Coins"
    category = "Merchant"

    column_list = [
        "id",
        "merchant_id",
        "coin_name",
        "symbol",
        "image",
    ]

    form_columns = [
        "merchant_id",
        "coin_name",
        "symbol",
        "image",
    ]


class CustomerAdmin(ModelView, model=Customer):
    icon = "fa-solid fa-user-group"
    name = "Customer"
    name_plural = "Customers"
    category = "Accounts"

    column_list = [
        Customer.id,
        Customer.email,
        Customer.first_name,
        Customer.last_name,
        Customer.username,
        Customer.mobile_number,
        Customer.type,
        Customer.created_at,
    ]

    form_columns = [
        Customer.email,
        Customer.first_name,
        Customer.last_name,
        Customer.username,
        Customer.mobile_number,
        Customer.type,
    ]

    column_details_exclude_list = ["password", "seller_associations", "sellers"]

    # Restrict view to customers only
    def get_query(self, request):
        return super().get_query(request).where(Customer.type == "customer")

    def get_count_query(self, request):
        return super().get_count_query(request).where(Customer.type == "customer")


admin_models = [
    UserAdmin,
    SellerAdmin,
    TransactionAdmin,
    RewardAdmin,
    RedeemRequestAdmin,
    BillAdmin,
    MerchantProfileAdmin,
    MerchantCoinAdmin,
    CustomerAdmin,
]
