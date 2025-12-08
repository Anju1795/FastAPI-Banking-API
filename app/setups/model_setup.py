from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime

from sqlalchemy.orm import relationship

from datetime import datetime

from app.setups.db_setup import Base

 

class Customer(Base):

    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, unique=True, index=True)

    accounts = relationship("Account", back_populates="owner")

 

class Account(Base):

    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(Integer, ForeignKey("customers.id"))

    balance = Column(Float, default=0.0)

    owner = relationship("Customer", back_populates="accounts")

    transfers_from = relationship("Transfer", back_populates="from_account", foreign_keys='Transfer.from_account_id')

    transfers_to = relationship("Transfer", back_populates="to_account", foreign_keys='Transfer.to_account_id')

 

class Transfer(Base):

    __tablename__ = "transfers"

    id = Column(Integer, primary_key=True, index=True)

    from_account_id = Column(Integer, ForeignKey("accounts.id"))

    to_account_id = Column(Integer, ForeignKey("accounts.id"))

    amount = Column(Float)

    timestamp = Column(DateTime, default=datetime.now)

    from_account = relationship("Account", foreign_keys=[from_account_id])

    to_account = relationship("Account", foreign_keys=[to_account_id])