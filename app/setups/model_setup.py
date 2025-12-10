from datetime import datetime
from app.setups.db_setup import Base
from sqlalchemy.orm import relationship
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime

# User model
class User(Base):
    """
    User table for authentication.
    """
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, index=True)
    password = Column(String)

# Customer model
class Customer(Base):
    """
    Customer table storing personal and financial info.
    """
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    age = Column(Integer)
    monthly_income = Column(Integer)
    address = Column(String)
    existing_loan_amount = Column(Integer)

    # Relationships
    accounts = relationship("Account", back_populates="owner")
    loans = relationship("Loans", back_populates="customer")
 
# Account model
class Account(Base):
    """
    Bank account table.
    """
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    account_type= Column(String, default="savings")
    balance = Column(Float, default=0.0)
    withdrawal_count = Column(Integer, default=0)

    # Relationship to customer
    owner = relationship("Customer", back_populates="accounts")

# Transaction model
class Transactions(Base):
    """
    Table for all account transactions: deposits, withdrawals, transfers.
    """
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"))
    transaction_type = Column(String)
    amount = Column(Float)
    timestamp = Column(DateTime, default=datetime.now)
    direction = Column(String)

# Loans model
class Loans(Base):
    """
    Loans table storing loan details and status.
    """
    __tablename__ = "loans"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    loan_type = Column(String)
    amount = Column(Float)
    interest_rate = Column(Float)
    status = Column(String, default="PENDING")
    amount_pending = Column(Float)
    created_at = Column(DateTime, default=datetime.now)
    closed_at = Column(DateTime, default=None)

     # Relationship to customer
    customer = relationship("Customer", back_populates="loans")