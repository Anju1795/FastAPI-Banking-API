from pydantic import BaseModel
from typing import Optional
from datetime import datetime

# User authentication schema
class UserLogin(BaseModel):
    """Input schema for user login."""
    username: str
    password: str

# Customer schemas
class CustomerCreate(BaseModel):
    """Input schema for creating a new customer."""
    name: str
    age: int
    monthly_income: int
    address: str
    existing_loan_amount: int
class CustomerResponse(BaseModel):
    """Response schema for customer data."""
    id: int
    name: str
    age: int
    monthly_income: int
    address: str
    existing_loan_amount: int
    class Config:
        orm_mode = True

# Account schemas
class AccountCreate(BaseModel):
    """Input schema for creating an account."""
    customer_id: int
    account_type: str
    initial_deposit: float
    withdrawal_count: int
class AccountResponse(BaseModel):
    """Response schema for account data."""
    id: int
    customer_id: int
    account_type: str
    balance: float
    withdrawal_count: int
    class Config:
        orm_mode = True
class AccountWithCustomerResponse(BaseModel):
    """Response schema combining account info with customer name."""
    id: int
    customer_id: int
    customer_name: str
    account_type: str
    balance: float
    class Config:
        orm_mode = True

# Transaction schemas
class TransferCreate(BaseModel):
    """Input schema for transferring money between accounts."""
    from_account_id: int
    to_account_id: int
    amount: float
class TransactionResponse(BaseModel):
    """Response schema for a single transaction."""
    id: int
    account_id: int
    transaction_type: str
    amount: float
    timestamp: datetime
    direction: str
    class Config:
        orm_mode = True
class TransferResponse(BaseModel):
    """Response schema for a transfer."""
    from_transaction: TransactionResponse
    to_transaction: TransactionResponse
    class Config:
        orm_mode = True
class DepositCreate(BaseModel):
    """Input schema for a deposit transaction."""
    account_id: int
    amount: float
class DepositResponse(BaseModel):
    """Response schema for a deposit."""
    id: int
    account_id: int
    amount: float
    timestamp: datetime
    class Config:
        orm_mode = True
class WithdrawRequest(BaseModel):
    """Input schema for withdrawal transaction."""
    account_id: int
    amount: float
class WithdrawResponse(BaseModel):
    """Response schema for a withdrawal."""
    id: int
    account_id: int
    amount: float
    timestamp: datetime
    class Config:
        orm_mode = True

# Loan schemas
class LoanRequest(BaseModel):
    """Input schema for creating a loan."""
    customer_id: int
    amount: float
    interest_rate: float
class LoanResponse(BaseModel):
    """Response schema for loan data."""
    id: int
    customer_id: int
    amount: float
    interest_rate: float
    status: str
    created_at: datetime
    amount_pending: float
    closed_at: Optional[datetime]
    class Config:
        orm_mode = True