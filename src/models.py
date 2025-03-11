from sqlalchemy import Column, Integer, String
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
    company: Mapped[str] = mapped_column(String(150), default="")
    email = Column(String, unique=True, index=True)
    mobile_number = Column(String, unique=True, index=True)
    password: Mapped[str] = mapped_column(String(128))
    last_login: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False)
    user_image: Mapped[str] = mapped_column(String(1048), nullable=True)
    type: Mapped[str] = mapped_column(String(50), nullable=False)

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


class Seller(User):
    __mapper_args__ = {"polymorphic_identity": "seller"}


class Customer(User):
    __mapper_args__ = {"polymorphic_identity": "customer"}
