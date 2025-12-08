from sqlalchemy.orm import Session

from app.setups import model_setup

def create_account(db: Session, customer_id: int, initial_deposit: float):

    account = model_setup.Account(customer_id=customer_id, balance=initial_deposit)

    db.add(account)

    db.commit()

    db.refresh(account)

    return account

 

def get_account(db: Session, account_id: int):

    return db.query(model_setup.Account).filter(model_setup.Account.id == account_id).first()

 

def get_balance(db: Session, account_id: int):

    account = get_account(db, account_id)

    if account:

        return account.balance

    return None