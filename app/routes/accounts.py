from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session

from app.setups import db_setup, schema_setup
import app.services as services

 

router = APIRouter(prefix="/accounts", tags=["Accounts"])

 

def get_db():

    db = db_setup.SessionLocal()

    try:

        yield db

    finally:

        db.close()

 

@router.post("/", response_model=schema_setup.AccountResponse)

def create_account(account: schema_setup.AccountCreate, db: Session = Depends(get_db)):

    return services.account_service.create_account(db, account.customer_id, account.initial_deposit)

 

@router.get("/{account_id}/balance")

def get_balance(account_id: int, db: Session = Depends(get_db)):

    balance = services.account_service.get_balance(db, account_id)

    if balance is None:

        raise HTTPException(status_code=404, detail="Account not found")

    return {"balance": balance}

 

@router.get("/{account_id}/transfers", response_model=list[schema_setup.TransferResponse])

def get_transfer_history(account_id: int, db: Session = Depends(get_db)):

    return services.transfer_service.get_transfers(db, account_id)