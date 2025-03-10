from dataclasses import Field
from typing import Optional

from pydantic import UUID4, EmailStr, field_validator
from database import BaseModel


class UserLoginResponseSchema(BaseModel):
    guid: UUID4 = Field(..., serialization_alias="guid")
    username: Optional[str] = None
    email: EmailStr
    first_name: str
    last_name: str
    company: str
    mobile_number: str
    user_image: str | None
    settings: dict

    class Config:
        from_attributes = True
