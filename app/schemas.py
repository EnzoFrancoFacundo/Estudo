from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class LoginRequest(BaseModel):
    username: str
    password: str

class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str
    full_name: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=8, max_length=50)

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: str
    is_active: bool
    created_at: datetime
    
    class Config:
        orm_mode = True

class AccountResponse(BaseModel):
    id: int
    account_number: str
    balance: float
    created_at: datetime
    
    class Config:
        orm_mode = True

class AccountDetailResponse(AccountResponse):
    user_id: int

class TransactionCreate(BaseModel):
    amount: float = Field(..., gt=0, description="Valor deve ser maior que zero")
    description: Optional[str] = None

class TransactionResponse(BaseModel):
    id: int
    type: str
    amount: float
    balance_before: float
    balance_after: float
    description: Optional[str]
    created_at: datetime
    
    class Config:
        orm_mode = True
