from pydantic import BaseModel, UUID4, EmailStr, Field
from typing import Optional


class UserLoginResponseSchema(BaseModel):
    uuid: UUID4 = Field(..., alias="uuid")
    username: Optional[str] = None
    email: EmailStr
    first_name: str
    last_name: str
    mobile_number: Optional[str] = None
    user_image: Optional[str] = None
    type: str
    token: str

    class Config:
        from_attributes = True

class UserResponseSchema(BaseModel):
    uuid: UUID4 = Field(..., alias="uuid")
    username: Optional[str] = None
    email: EmailStr
    first_name: str
    last_name: str
    mobile_number: Optional[str] = None
    user_image: Optional[str] = None
    type: str
    id: int

    class Config:
        from_attributes = True
