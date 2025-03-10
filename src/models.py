from sqlalchemy import Column, Integer, String
from src.database import BaseModel, RemoveBaseFieldsMixin, metadata


class User(BaseModel):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    mobile_number = Column(String, unique=True, index=True)
