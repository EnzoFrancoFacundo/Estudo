from fastapi import FastAPI, Depends, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from contextlib import asynccontextmanager
from typing import List

from app.config import settings
from app.database import get_db, init_db
from app.models import User
from app.schemas import Token, LoginRequest, UserCreate, UserResponse, AccountResponse, AccountDetailResponse, TransactionCreate, TransactionResponse
from app.security import get_password_hash, verify_password, create_access_token, get_current_active_user
from app.services import UserService, AccountService, TransactionService

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(title=settings.PROJECT_NAME, version=settings.VERSION, lifespan=lifespan)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/")
async def root():
    return {"status": "online", "message": "Bank API is running"}

@app.post(f"{settings.API_PREFIX}/register", response_model=UserResponse, status_code=201, tags=["Auth"])
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    hashed_password = get_password_hash(user_data.password)
    return await UserService.create_user(db, user_data.username, user_data.email, user_data.full_name, hashed_password)

@app.post(f"{settings.API_PREFIX}/login", response_model=Token, tags=["Auth"])
async def login(login_data: LoginRequest, db: AsyncSession = Depends(get_db)):
    user = await UserService.get_user_by_username(db, login_data.username)
    
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciais inválidas")
    
    access_token = create_access_token(data={"sub": user.username, "user_id": user.id})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post(f"{settings.API_PREFIX}/accounts", response_model=AccountResponse, status_code=201, tags=["Accounts"])
async def create_account(current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    return await AccountService.create_account(db, current_user)

@app.get(f"{settings.API_PREFIX}/accounts/me", response_model=AccountDetailResponse, tags=["Accounts"])
async def get_my_account(current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    return await AccountService.get_account_by_user_id(db, current_user.id)

@app.post(f"{settings.API_PREFIX}/transactions/deposit", response_model=TransactionResponse, status_code=201, tags=["Transactions"])
async def make_deposit(transaction: TransactionCreate, current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    account = await AccountService.get_account_by_user_id(db, current_user.id)
    return await TransactionService.deposit(db, current_user, account, transaction.amount, transaction.description)

@app.post(f"{settings.API_PREFIX}/transactions/withdraw", response_model=TransactionResponse, status_code=201, tags=["Transactions"])
async def make_withdrawal(transaction: TransactionCreate, current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    account = await AccountService.get_account_by_user_id(db, current_user.id)
    return await TransactionService.withdraw(db, current_user, account, transaction.amount, transaction.description)

@app.get(f"{settings.API_PREFIX}/transactions/statement", response_model=List[TransactionResponse], tags=["Transactions"])
async def get_statement(days: int = Query(default=30, ge=1, le=365), current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    account = await AccountService.get_account_by_user_id(db, current_user.id)
    return await TransactionService.get_statement(db, current_user.id, account.id, days)
