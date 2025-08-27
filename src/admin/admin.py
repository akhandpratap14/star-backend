import io
from fastapi import Request, UploadFile
from markupsafe import Markup
from sqlalchemy import delete, select
from sqladmin import ModelView
from src.database import async_session_maker
from wtforms.fields import FileField
from wtforms.validators import Optional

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
from src.utility.utils import get_hashed_password
from src.utility.aws import upload_merchant_image, upload_reward_image

class UserAdmin(ModelView, model=User):
    icon = "fa-solid fa-user"
    column_list = [
        User.id,
        User.email,
        User.first_name,
        User.last_name,
        User.mobile_number,
        User.type,

    ]

    form_columns = [
        User.email,
        User.first_name,
        User.last_name,
        User.username,
        User.user_image,
        User.mobile_number,
        User.password,
        User.type,
        User.is_deleted,
    ]

    column_details_exclude_list = ["merchant_profile"]

    async def on_model_change(self, form, model, is_created):

        if form.password.data:  
            model.password = get_hashed_password(form.password.data)
        return model


class SellerAdmin(ModelView, model=Seller):
    icon = "fa-solid fa-store"
    name = "Seller"
    name_plural = "Sellers"
    category = "Accounts"

    column_list = [
        Seller.id,
        Seller.email,
        Seller.first_name,
        Seller.username,
        Seller.mobile_number,
        Seller.type,
    ]

    form_columns = [
        Seller.email,
        Seller.first_name,
        Seller.last_name,
        Seller.username,
        Seller.mobile_number,
        Seller.type,
        Seller.password,
        Seller.is_deleted
    ]

    column_details_exclude_list = ["merchant_profile", "password"]

    def get_query(self, request):
        return super().get_query(request).where(Seller.type == "seller")

    def get_count_query(self, request):
        return super().get_count_query(request).where(Seller.type == "seller")

    async def insert_model(self, request: Request, data: dict):
        """Handle seller creation with related records"""

        if "password" in data and data["password"]:
            data["password"] = get_hashed_password(data["password"])
        
        data["type"] = "seller"

        async with async_session_maker() as session:
            try:
                seller = Seller(**data)
                session.add(seller)
                await session.flush() 
                
                merchant_profile = MerchantProfile(
                    merchant_id=seller.id,
                    store_name=None,
                    image_url=None,
                    about=None,
                    tags=[],
                    earn_coin=0,
                    spent_on=0,
                    address=None,
                )
                session.add(merchant_profile)

                merchant_coin = MerchantCoin(
                    merchant_id=seller.id,
                    coin_name=None,
                    symbol=None,
                    image=None,
                )
                session.add(merchant_coin)

                await session.commit()
                await session.refresh(seller)
                return seller

            except Exception as e:
                await session.rollback()
                raise e

    async def update_model(self, request: Request, pk: int, data: dict):
        """Handle seller update with related record updates"""

        if "password" in data and data["password"]:
            data["password"] = get_hashed_password(data["password"])
        else:
            data.pop("password", None)  # Don't update if empty

        seller = await super().update_model(request, pk, data)

        if "is_deleted" in data:
            async with async_session_maker() as session:
                try:
                    is_deleted = data["is_deleted"]

                    profile = await session.scalar(
                        select(MerchantProfile).where(MerchantProfile.merchant_id == pk)
                    )
                    if profile:
                        profile.is_deleted = is_deleted

                    coin = await session.scalar(
                        select(MerchantCoin).where(MerchantCoin.merchant_id == pk)
                    )
                    if coin:
                        coin.is_deleted = is_deleted

                    await session.commit()
                    
                except Exception as e:
                    await session.rollback()
        
        return seller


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
        Reward.id,
        Reward.merchant_id,
        Reward.rewards_name,
        Reward.description,
        Reward.required_coins,
        Reward.image
    ]

    form_overrides = {
        'image': FileField 
    }

    form_args = {
        'image_url': {
            'label': 'Upload Profile Image',
            'validators': [Optional()],
            'render_kw': {'accept': 'image/*'}
        }
    }

    form_columns = [
        Reward.merchant_id,
        Reward.rewards_name,
        Reward.description,
        Reward.required_coins,
        Reward.merchant,
        Reward.image
    ]

    column_formatters = {
        Reward.image: lambda obj, prop: Markup(
            f'<img src="{obj.image}" style="width:60px;height:60px;object-fit:cover;border-radius:4px;">' 
            if obj.image else '<span style="color:#999;">No Image</span>'
        )
    }

    column_formatters_detail = {
        Reward.image: lambda obj, prop: Markup(
            f'<div><img src="{obj.image}" style="max-width:300px;height:auto;border-radius:8px;"><br>'
            f'<small style="color:#666;">Current: {obj.image}</small></div>' 
            if obj.image else '<span style="color:#999;">No Image</span>'
        )
    }

    async def update_model(self, request: Request, pk: int, data: dict):
        """Handle update with file upload"""

        image = data.pop("image", None)

        if image and hasattr(image, 'filename') and image.filename:
            try:
                image = await upload_reward_image(pk, image) 
                data["image"] = image
                
            except Exception as e:
                current_reward = await self.get_one(pk)
                data["image"] = current_reward.image if current_reward else None
        else:
            current_reward = await self.get_one(pk)
            data["image"] = current_reward.image if current_reward else None
        
        print(f"Final data for database: {data}")

        merchant_reward = await super().update_model(request, pk, data)
        
        return merchant_reward

    async def insert_model(self, request: Request, data: dict):
        """Handle creation with file upload"""

        image = data.pop("url", None)

        data["image"] = None

        merchant_reward = await super().insert_model(request, data)
        
        if merchant_reward and hasattr(merchant_reward, 'filename') and merchant_reward.filename:
            try:
                image = await upload_merchant_image(merchant_reward.merchant_id, merchant_reward)
                merchant_reward.image = image
                
            except Exception as e:
                print(f"Error uploading image: {e}")
        
        return merchant_reward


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

    can_delete = False  

    column_list = [
        "id",
        "merchant_id",
        "store_name",
        MerchantProfile.image_url, 
    ]

    column_labels = {
        "image_url": "Profile Image"
    }

    form_overrides = {
        'image_url': FileField 
    }

    form_args = {
        'image_url': {
            'label': 'Upload Profile Image',
            'validators': [Optional()],
            'render_kw': {'accept': 'image/*'}
        }
    }

    form_columns = [
        MerchantProfile.store_name,
        MerchantProfile.about, 
        MerchantProfile.address,
        MerchantProfile.earn_coin,
        MerchantProfile.spent_on,
        MerchantProfile.image_url,
    ]

    column_formatters = {
        MerchantProfile.image_url: lambda obj, prop: Markup(
            f'<img src="{obj.image_url}" style="width:60px;height:60px;object-fit:cover;border-radius:4px;">' 
            if obj.image_url else '<span style="color:#999;">No Image</span>'
        )
    }

    column_formatters_detail = {
        MerchantProfile.image_url: lambda obj, prop: Markup(
            f'<div><img src="{obj.image_url}" style="max-width:300px;height:auto;border-radius:8px;"><br>'
            f'<small style="color:#666;">Current: {obj.image_url}</small></div>' 
            if obj.image_url else '<span style="color:#999;">No Image</span>'
        )
    }

    async def update_model(self, request: Request, pk: int, data: dict):
        """Handle update with file upload"""

        profile_image = data.pop("image_url", None)

        if profile_image and hasattr(profile_image, 'filename') and profile_image.filename:
            try:
                image_url = await upload_merchant_image(pk, profile_image) 
                data["image_url"] = image_url
                
            except Exception as e:
                current_profile = await self.get_one(pk)
                data["image_url"] = current_profile.image_url if current_profile else None
        else:
            current_profile = await self.get_one(pk)
            data["image_url"] = current_profile.image_url if current_profile else None
        
        print(f"Final data for database: {data}")

        merchant_profile = await super().update_model(request, pk, data)
        
        return merchant_profile

    async def insert_model(self, request: Request, data: dict):
        """Handle creation with file upload"""

        profile_image = data.pop("image_url", None)

        data["image_url"] = None

        merchant_profile = await super().insert_model(request, data)
        
        if profile_image and hasattr(profile_image, 'filename') and profile_image.filename:
            try:
                image_url = await upload_merchant_image(merchant_profile.merchant_id, profile_image)
                merchant_profile.image_url = image_url
                
            except Exception as e:
                print(f"Error uploading image: {e}")
        
        return merchant_profile
        

class MerchantCoinAdmin(ModelView, model=MerchantCoin):
    icon = "fa-solid fa-coins"
    name = "Merchant Coin"
    name_plural = "Merchant Coins"
    category = "Merchant"

    can_delete = False  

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
