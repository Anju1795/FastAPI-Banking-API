from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session

from app.setups import db_setup, schema_setup, model_setup
import app.services.account_services as account_services
import app.services.transfer_service as transfer_services

 

router = APIRouter(prefix="/accounts", tags=["Accounts"])

 

def get_db():

    db = db_setup.SessionLocal()

    try:

        yield db

    finally:

        db.close()

 

# routers/accounts.py
@router.post("/", response_model=schema_setup.AccountResponse)
def create_account(account: schema_setup.AccountCreate, db: Session = Depends(get_db)):
    # Check if customer exists
    customer = db.query(model_setup.Customer).filter(model_setup.Customer.id == account.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    new_account = model_setup.Account(customer_id=account.customer_id, balance=account.initial_deposit)
    db.add(new_account)
    db.commit()
    db.refresh(new_account)
    return new_account

@router.get("/customer/{customer_id}", response_model=list[schema_setup.AccountWithCustomerResponse])
def get_accounts_by_customer(customer_id: int, db: Session = Depends(get_db)):
    accounts = account_services.get_accounts_by_customer(db, customer_id)
    if not accounts:
        raise HTTPException(status_code=404, detail="No accounts found for this customer")

    # Add customer name manually
    result = []
    for account in accounts:
        result.append({
            "id": account.id,
            "customer_id": account.customer_id,
            "customer_name": account.owner.name,  # relationship from Account -> Customer
            "balance": account.balance
        })
    return result

@router.get("/{account_id}/balance")

def get_balance(account_id: int, db: Session = Depends(get_db)):

    balance = account_services.get_balance(db, account_id)

    if balance is None:

        raise HTTPException(status_code=404, detail="Account not found")

    return {"balance": balance}

 

@router.get("/{account_id}/transfers", response_model=list[schema_setup.TransferResponse])

def get_transfer_history(account_id: int, db: Session = Depends(get_db)):

    return transfer_services.get_transfers(db, account_id)