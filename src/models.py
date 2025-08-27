import enum
from sqlalchemy import ARRAY, Column, Integer, String
from src.database import BaseModel, RemoveBaseFieldsMixin, metadata
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, date
from typing import Any, List, Optional
from sqlalchemy import column

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    LargeBinary,
    String,
    Table,
    Date,
)
from sqlalchemy.dialects.postgresql import UUID
import uuid


class BillStatus(enum.Enum):
    pending = "pending"
    approved = "approved"
    discard = "discard"


class RedeemRequestStatus(enum.Enum):
    pending = "pending"
    approved = "approved"
    discard = "discard"


class User(BaseModel):
    __tablename__ = "users"
    __mapper_args__ = {"polymorphic_on": "type", "polymorphic_identity": "user"}

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    uuid: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), unique=True, default=uuid.uuid4
    )
    first_name: Mapped[str] = mapped_column(String(150), default="")
    last_name: Mapped[str] = mapped_column(String(150), default="")

    username: Mapped[Optional[str]] = mapped_column(
        String(150), unique=True, nullable=True
    )
    email = Column(String, unique=True, index=True)
    mobile_number = Column(String, unique=True, index=True, nullable=True)
    password: Mapped[str] = mapped_column(String(128))
    last_login: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False)
    user_image: Mapped[str] = mapped_column(String(1048), nullable=True)
    type: Mapped[str] = mapped_column(String(50), nullable=False)

    merchant_profile = relationship(
        "MerchantProfile", back_populates="user", uselist=False, cascade="all, delete-orphan",
    )

    # Indexes
    __table_args__ = (
        Index("idx_user_on_email_username", "email", "username"),
        Index(
            "idx_user_partial_on_email_not_deleted",
            "email",
            "is_deleted",
            postgresql_concurrently=True,
            postgresql_where=(column("is_deleted").is_(False)),
        ),
    )


class Admin(User):
    __mapper_args__ = {"polymorphic_identity": "admin"}


class CustomerSeller(BaseModel):
    __tablename__ = "customer_seller"

    customer_id = Column(ForeignKey("users.id"), primary_key=True)
    seller_id = Column(ForeignKey("users.id"), primary_key=True)
    added_on = Column(DateTime, default=datetime.utcnow)

    customer = relationship(
        "Customer",
        back_populates="seller_associations",
        foreign_keys=[customer_id],
    )
    seller = relationship(
        "Seller",
        back_populates="customer_associations",
        foreign_keys=[seller_id],
    )


class Customer(User):
    __mapper_args__ = {"polymorphic_identity": "customer"}

    seller_associations = relationship(
        "CustomerSeller",
        back_populates="customer",
        foreign_keys="CustomerSeller.customer_id",
    )
    sellers = relationship(
        "Seller",
        secondary=CustomerSeller.__table__,
        primaryjoin="Customer.id==CustomerSeller.customer_id",
        secondaryjoin="Seller.id==CustomerSeller.seller_id",
        viewonly=True,
    )


class Seller(User):
    __mapper_args__ = {"polymorphic_identity": "seller"}

    customer_associations = relationship(
        "CustomerSeller",
        back_populates="seller",
        foreign_keys="CustomerSeller.seller_id",
    )
    customers = relationship(
        "Customer",
        secondary=CustomerSeller.__table__,  
        primaryjoin="Seller.id==CustomerSeller.seller_id",
        secondaryjoin="Customer.id==CustomerSeller.customer_id",
        viewonly=True,
    )

    rewards = relationship(
        "Reward", 
        back_populates="merchant",
        foreign_keys="Reward.merchant_id"
    )

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"

    def __repr__(self):
        return f"<Seller {self.id}: {self.first_name} {self.last_name}>"

class MerchantProfile(BaseModel):
    __tablename__ = "merchant_profiles"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    merchant_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True
    )
    store_name: Mapped[str] = mapped_column(String(255), nullable=True)
    image_url: Mapped[Optional[str]] = mapped_column(String(1048), nullable=True)
    about: Mapped[Optional[str]] = mapped_column(String(2048), nullable=True)
    tags: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=True)
    earn_coin: Mapped[int] = mapped_column(Integer, default=0, nullable=True)
    spent_on: Mapped[int] = mapped_column(Integer, default=0, nullable=True)
    address: Mapped[Optional[str]] = mapped_column(String(1024), nullable=True)

    user = relationship("User", back_populates="merchant_profile", passive_deletes=True)

    merchant_coin = relationship(
        "MerchantCoin",
        primaryjoin="MerchantProfile.merchant_id == foreign(MerchantCoin.merchant_id)",
        uselist=False,
        cascade="all, delete-orphan",
        passive_deletes=True
    )

    reviews = relationship("Review", back_populates="merchant", cascade="all, delete-orphan")

class MerchantCoin(BaseModel):
    __tablename__ = "merchant_coins"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    merchant_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True
    )
    coin_name: Mapped[str] = mapped_column(String(100), nullable=True)
    symbol: Mapped[str] = mapped_column(String(10), nullable=True)
    image: Mapped[Optional[str]] = mapped_column(String(1048), nullable=True)

    transactions: Mapped[List["Transaction"]] = relationship(
        "Transaction", back_populates="merchant_coin"
    )


class CustomerWallet(BaseModel):
    __tablename__ = "customer_wallets"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    merchant_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    total_coins: Mapped[int] = mapped_column(Integer, default=0)


class Bill(BaseModel):
    __tablename__ = "bills"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    merchant_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    bill_image: Mapped[str] = mapped_column(String(1048))
    bill_amount: Mapped[int] = mapped_column(Integer)
    status: Mapped[BillStatus] = mapped_column(
        Enum(BillStatus), default=BillStatus.pending
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow
    )

    transaction: Mapped["Transaction"] = relationship(
        "Transaction", back_populates="bill", uselist=False
    )


class Transaction(BaseModel):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    merchant_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    merchant_coin_id: Mapped[int] = mapped_column(
        ForeignKey("merchant_coins.id"), nullable=False
    )
    coins_redeemed: Mapped[int] = mapped_column(Integer, default=0)
    coins_earned: Mapped[int] = mapped_column(Integer, default=0)
    description: Mapped[str] = mapped_column(String(255), nullable=True)
    tag: Mapped[str] = mapped_column(String(10), nullable=True)
    transaction_reference: Mapped[str] = mapped_column(
        String(25), unique=True, nullable=False
    )
    bill_id: Mapped[int] = mapped_column(
        ForeignKey("bills.id"), unique=True, nullable=True
    )
    reward_id: Mapped[Optional[int]] = mapped_column( 
        ForeignKey("rewards.id"), nullable=True
    )
    redeem_request_id: Mapped[int] = mapped_column(
        ForeignKey("redeem_request.id"), unique=True, nullable=True
    )

    bill: Mapped["Bill"] = relationship(
        "Bill", back_populates="transaction", uselist=False
    )
    redeem_request: Mapped["RedeemRequest"] = relationship(
        "RedeemRequest", back_populates="transaction", uselist=False
    )
    merchant_coin: Mapped["MerchantCoin"] = relationship(
        "MerchantCoin", back_populates="transactions"
    )
    reward: Mapped[Optional["Reward"]] = relationship(
        "Reward", back_populates="transactions"
    )


class Reward(BaseModel):
    __tablename__ = "rewards"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    merchant_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    rewards_name: Mapped[str] = mapped_column(String(255))
    description: Mapped[Optional[str]] = mapped_column(String(1048))
    required_coins: Mapped[int] = mapped_column(Integer)
    url: Mapped[Optional[str]] = mapped_column(String(1048), nullable=True)
    image: Mapped[str] = mapped_column(String(1048), nullable=True)

    merchant = relationship(
        "Seller", 
        back_populates="rewards",
        foreign_keys=[merchant_id],
        primaryjoin="and_(Reward.merchant_id == Seller.id, Seller.type == 'seller')"
    )
    transactions: Mapped[List["Transaction"]] = relationship(
        "Transaction", back_populates="reward"
    )


class RedeemRequest(BaseModel):

    __tablename__ = "redeem_request"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    merchant_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    customer_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    redeem_amount: Mapped[int] = mapped_column(Integer)
    status: Mapped[RedeemRequestStatus] = mapped_column(
        Enum(RedeemRequestStatus), default=RedeemRequestStatus.pending
    )

    transaction: Mapped["Transaction"] = relationship(
        "Transaction", back_populates="redeem_request", uselist=False
    )


class CustomerMerchantLink(BaseModel):
    __tablename__ = "customer_merchant_links"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    merchant_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)

    __table_args__ = (
        Index(
            "uq_customer_merchant",
            "customer_id",
            "merchant_id",
            unique=True,
        ),
    )

class Review(BaseModel):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    merchant_id: Mapped[int] = mapped_column(ForeignKey("merchant_profiles.id"), index=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    rating: Mapped[int] = mapped_column(Integer)  # 1 to 5
    comment: Mapped[Optional[str]] = mapped_column(String(1024))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    merchant = relationship("MerchantProfile", back_populates="reviews")
    customer = relationship("Customer")



