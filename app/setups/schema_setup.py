from pydantic import BaseModel

from datetime import datetime

 

# Input for creating account

class AccountCreate(BaseModel):

    customer_id: int

    initial_deposit: float

 

# Response for account

class AccountResponse(BaseModel):

    id: int

    customer_id: int

    balance: float

 

    class Config:

        orm_mode = True

 

# Transfer input

class TransferCreate(BaseModel):

    from_account_id: int

    to_account_id: int

    amount: float

 

# Transfer response

class TransferResponse(BaseModel):

    id: int

    from_account_id: int

    to_account_id: int

    amount: float

    timestamp: datetime

 

    class Config:

        orm_mode = True