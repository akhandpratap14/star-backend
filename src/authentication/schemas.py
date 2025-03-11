from pydantic import BaseModel, UUID4, EmailStr, Field
from typing import Optional


class UserLoginResponseSchema(BaseModel):
    uuid: UUID4 = Field(..., alias="uuid")
    username: Optional[str] = None
    email: EmailStr
    first_name: str
    last_name: str
    company: str
    mobile_number: str
    user_image: Optional[str] = None
    type: str

    class Config:
        from_attributes = True
