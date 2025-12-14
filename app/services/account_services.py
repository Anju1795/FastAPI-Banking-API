from typing import List, Optional
from sqlalchemy.orm import Session
from app.setups import model_setup
from app.miscellaneous.logger_setup import setup_logger
logger = setup_logger(__name__, log_file=r'logs\bank_app.log')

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
    try:
        # Check if customer exists
        customer = db.query(model_setup.Customer).filter(
            model_setup.Customer.id == customer_id
        ).first()

        if customer is None:
            logger.error("Account creation failed: Customer %s does not exist", customer_id)
            raise ValueError("Customer does not exist")

        # Age restriction rule
        if customer.age < 18 and account_type.lower() in ["current", "fixed"]:
            logger.error( "Account creation failed: Customer %s under 18 cannot open %s account",
                    customer_id, account_type)
            raise ValueError("Customers under 18 years old can only start a savings account.")

        # Create the account
        account = model_setup.Account(
            customer_id=customer.id,
            balance=initial_deposit,
            account_type=account_type,
            withdrawal_count=count
        )

        if account.balance <= 0:
            logger.error( "Account creation failed: Customer %s initial deposit invalid (%.2f)",
                    customer_id, initial_deposit )
            raise ValueError("Minimum initial depoit is 10 for an account opening")

        db.add(account)
        db.commit()
        db.refresh(account)
        logger.info( "Account created successfully | customer_id=%s account_type=%s initial_deposit=%.2f",
                customer_id, account_type, initial_deposit )
        return account
    except Exception as e:
        logger.exception("Unexpected error during account creation for customer %s: %s", customer_id, str(e))
        raise

def get_account(db: Session, account_id: int) -> Optional[model_setup.Account]:
    """
    Retrieve an account by its ID.
    Args:
        db (Session): SQLAlchemy database session.
        account_id (int): ID of the account to fetch.
    Returns:
        Optional[model_setup.Account]: The account object if found, otherwise None.
    """
    account = db.query(model_setup.Account).filter(
        model_setup.Account.id == account_id
    ).first()
    if account:
        logger.info("Fetched account %s successfully", account_id)
    else:
        logger.warning("Account %s not found", account_id)
    return account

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
        logger.error("Fetching accounts failed: Customer %s not found", customer_id)
        raise ValueError("Customer not found.")
    accounts =  db.query(model_setup.Account).filter(
        model_setup.Account.customer_id == customer_id
    ).all()
    logger.info("Fetched %s accounts for customer %s", len(accounts), customer_id)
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
        logger.error("Balance fetch failed: Account %s not found", account_id)
        raise ValueError("Account not found")
    logger.info("Fetched balance for account %s: %.2f", account_id, account.balance)
    return account.balance