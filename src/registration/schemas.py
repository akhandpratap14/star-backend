from typing import Optional, Literal
from fastapi import Form
from pydantic import UUID4, BaseModel, EmailStr, Field


class UserRegisterSchema:
    def __init__(
        self,
        email: EmailStr = Form(...),
        password: str = Form(min_length=6, max_length=128),
        first_name: str = Form(max_length=150),
        last_name: str = Form(max_length=150),
        username: Optional[str] = Form(None, max_length=150),
        mobile_number: str = Form(None, max_length=150),
        company: Optional[str] = Form(None, max_length=150),
        type: Literal["admin", "seller", "customer"] = Form(
            ...
        ),  # Ensuring valid user types
    ):
        self.email = email
        self.password = password
        self.first_name = first_name
        self.last_name = last_name
        self.mobile_number = mobile_number
        self.company = company
        self.type = type
        self.username = (
            username or f"{self.first_name.lower()}_{self.last_name.lower()}"
        )


class UserRegisterResponseSchema(BaseModel):
    uuid: UUID4 = Field(..., serialization_alias="uuid")
    username: Optional[str] = None
    email: EmailStr
    first_name: str
    last_name: str
    company: Optional[str] = None
    mobile_number: str
    user_image: Optional[str] = None
    type: Literal["admin", "seller", "customer"]

    class Config:
        from_attributes = True
