from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from fastapi import HTTPException, status
from datetime import datetime, timedelta
import random
import string
from typing import List, Optional
from app.models import User, Account, Transaction, TransactionType

class UserService:
    @staticmethod
    async def create_user(db: AsyncSession, username: str, email: str, full_name: str, hashed_password: str) -> User:
        result = await db.execute(select(User).where((User.username == username) | (User.email == email)))
        if result.scalar_one_or_none():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username ou email já cadastrado")
        
        user = User(username=username, email=email, full_name=full_name, hashed_password=hashed_password)
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user
    
    @staticmethod
    async def get_user_by_username(db: AsyncSession, username: str) -> Optional[User]:
        result = await db.execute(select(User).where(User.username == username))
        return result.scalar_one_or_none()

class AccountService:
    @staticmethod
    async def create_account(db: AsyncSession, user: User) -> Account:
        result = await db.execute(select(Account).where(Account.user_id == user.id))
        if result.scalar_one_or_none():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuário já possui conta")
        
        account = Account(user_id=user.id, account_number=''.join(random.choices(string.digits, k=10)), balance=0.0)
        db.add(account)
        await db.commit()
        await db.refresh(account)
        return account
    
    @staticmethod
    async def get_account_by_user_id(db: AsyncSession, user_id: int) -> Account:
        result = await db.execute(select(Account).where(Account.user_id == user_id))
        account = result.scalar_one_or_none()
        if not account:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conta não encontrada")
        return account

class TransactionService:
    @staticmethod
    async def deposit(db: AsyncSession, user: User, account: Account, amount: float, description: str = None) -> Transaction:
        if amount <= 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Valor deve ser positivo")
        
        balance_before = account.balance
        account.balance += amount
        
        transaction = Transaction(
            user_id=user.id, account_id=account.id, type=TransactionType.DEPOSIT,
            amount=amount, balance_before=balance_before, balance_after=account.balance,
            description=description or "Depósito realizado"
        )
        
        db.add(transaction)
        await db.commit()
        await db.refresh(transaction)
        return transaction
    
    @staticmethod
    async def withdraw(db: AsyncSession, user: User, account: Account, amount: float, description: str = None) -> Transaction:
        if amount <= 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Valor deve ser positivo")
        
        if account.balance < amount:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Saldo insuficiente")
        
        balance_before = account.balance
        account.balance -= amount
        
        transaction = Transaction(
            user_id=user.id, account_id=account.id, type=TransactionType.WITHDRAWAL,
            amount=amount, balance_before=balance_before, balance_after=account.balance,
            description=description or "Saque realizado"
        )
        
        db.add(transaction)
        await db.commit()
        await db.refresh(transaction)
        return transaction
    
    @staticmethod
    async def get_statement(db: AsyncSession, user_id: int, account_id: int, days: int = 30) -> List[Transaction]:
        start_date = datetime.utcnow() - timedelta(days=days)
        result = await db.execute(
            select(Transaction).where(
                and_(Transaction.user_id == user_id, Transaction.account_id == account_id, Transaction.created_at >= start_date)
            ).order_by(Transaction.created_at.desc())
        )
        return result.scalars().all()
