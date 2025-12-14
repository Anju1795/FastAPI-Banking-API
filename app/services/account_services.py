from typing import List, Optional
from sqlalchemy.orm import Session
from app.setups import model_setup

def create_account(
    db: Session,
    customer_id: int,
    initial_deposit: float,
    account_type: str,
    count: int
) -> model_setup.Account:
    """
    Create a new bank account for a customer.
    Args:
        db (Session): SQLAlchemy database session.
        customer_id (int): ID of the customer for whom the account is created.
        initial_deposit (float): Initial deposit amount.
        account_type (str): Type of account ("savings", "current", "fixed").
        count (int): Initial withdrawal count for the account.
    Returns:
        model_setup.Account: The newly created account object.
    Raises:
        ValueError: If the customer does not exist.
        ValueError: If customer is under 18 and tries to open a current or fixed account.
    """
    # Check if customer exists
    customer = db.query(model_setup.Customer).filter(
        model_setup.Customer.id == customer_id
    ).first()

    if customer is None:
        raise ValueError("Customer does not exist")

    # Age restriction rule
    if customer.age < 18 and account_type.lower() in ["current", "fixed"]:
        raise ValueError("Customers under 18 years old can only start a savings account.")

    # Create the account
    account = model_setup.Account(
        customer_id=customer.id,
        balance=initial_deposit,
        account_type=account_type,
        withdrawal_count=count
    )

    if account.balance <= 0:
        raise ValueError("Minimum initial depoit is 10 for an account opening")
    
    db.add(account)
    db.commit()
    db.refresh(account)
    return account

def get_account(db: Session, account_id: int) -> Optional[model_setup.Account]:
    """
    Retrieve an account by its ID.
    Args:
        db (Session): SQLAlchemy database session.
        account_id (int): ID of the account to fetch.
    Returns:
        Optional[model_setup.Account]: The account object if found, otherwise None.
    """
    return db.query(model_setup.Account).filter(
        model_setup.Account.id == account_id
    ).first()

def get_accounts_by_customer(db: Session, customer_id: int) -> List[model_setup.Account]:
    """
    Retrieve all accounts associated with a given customer.
    Args:
        db (Session): SQLAlchemy database session.
        customer_id (int): ID of the customer.
    Returns:
        List[model_setup.Account]: List of account objects belonging to the customer.
    """
    customer = db.query(model_setup.Customer).filter(
        model_setup.Customer.id == customer_id
    ).first()

    if not customer:
        raise ValueError("Customer not found.")
    accounts =  db.query(model_setup.Account).filter(
        model_setup.Account.customer_id == customer_id
    ).all()
    return accounts

def get_balance(db: Session, account_id: int) -> Optional[float]:
    """
    Get the balance of a specific account.
    Args:
        db (Session): SQLAlchemy database session.
        account_id (int): ID of the account.
    Returns:
        Optional[float]: Balance amount if account exists, else None.
    """
    account = get_account(db, account_id)
    if not account:
        raise ValueError("Account not found")
    return account.balance