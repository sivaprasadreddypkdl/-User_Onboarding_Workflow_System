from pydantic import BaseModel, EmailStr
from typing import Optional
from enum import Enum


class UserStatus(str, Enum):
    PENDING = 'PENDING'
    APPROVED = 'APPROVED'
    REJECTED = 'REJECTED'


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: Optional[str]
    age: Optional[int]


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: Optional[str]
    age: Optional[int]
    status: UserStatus

    class Config:
        orm_mode = True


class Token(BaseModel):
    access_token: str
    token_type: str
