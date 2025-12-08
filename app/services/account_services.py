from sqlalchemy.orm import Session

from app.setups import model_setup

def create_account(db: Session, name: str, initial_deposit: float):
    # Check if customer already exists
    customer = db.query(model_setup.Customer).filter(model_setup.Customer.name == name).first()

    if customer is None:
        # Create new customer
        customer = model_setup.Customer(name=name)
        db.add(customer)
        db.commit()
        db.refresh(customer)

    # Create bank account
    account = model_setup.Account(
        customer_id=customer.id,
        balance=initial_deposit
    )
    db.add(account)
    db.commit()
    db.refresh(account)

    return account

def get_account(db: Session, account_id: int):

    return db.query(model_setup.Account).filter(model_setup.Account.id == account_id).first()

def get_accounts_by_customer(db: Session, customer_id: int):
    return db.query(model_setup.Account).filter(model_setup.Account.customer_id == customer_id).all()

def get_balance(db: Session, account_id: int):

    account = get_account(db, account_id)

    if account:

        return account.balance

    return None