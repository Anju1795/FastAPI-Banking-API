import pytest
from sqlalchemy.orm import Session
from app.services.account_services import create_account, get_balance, get_accounts_by_customer
from app.setups import model_setup

def create_test_customer(db: Session, age: int = 25) -> model_setup.Customer:
    """
    Helper function to create a test customer in the test database.
    Args:
        db (Session): SQLAlchemy test session.
        age (int): Age of the customer. Defaults to 25.
    Returns:
        Customer: The created customer object.
    """
    customer = model_setup.Customer(
        name="Test User",
        age=age,
        address="Test Street",
        monthly_income=3000,
        existing_loan_amount=0
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer

def test_create_account_customer_not_exist(db: Session):
    """
    Ensure ValueError is raised if account is created for a non-existent customer.
    """
    with pytest.raises(ValueError):
        create_account(
            db, customer_id=-1, initial_deposit=100,
            account_type="savings", count=0 )

@pytest.mark.parametrize("acc_type", ["current", "fixed"])
def test_underage_cannot_open_current_or_fixed(db: Session, acc_type: str):
    """
    Ensure customers under 18 cannot open current or fixed deposit accounts.
    """
    customer = create_test_customer(db, age=16)
    with pytest.raises(ValueError):
        create_account(
            db, customer_id=customer.id,
            initial_deposit=100, account_type=acc_type,
            count=0 )

def test_underage_can_open_savings(db: Session):
    """
    Ensure customers under 18 can open a savings account.
    """
    customer = create_test_customer(db, age=16)
    account = create_account(
        db, customer_id=customer.id, initial_deposit=100, 
        account_type="savings", count=0 )
    assert account is not None
    assert account.balance == 100

@pytest.mark.parametrize("acc_type", ["current", "fixed", "savings"])
def test_adult_can_open_any_account(db: Session, acc_type: str):
    """
    Ensure customers aged 18+ can open ANY type of account.
    """
    customer = create_test_customer(db, age=25)
    account = create_account(
        db, customer_id=customer.id, initial_deposit=200,
        account_type=acc_type, count=2 )
    assert account.account_type == acc_type
    assert account.balance == 200
    assert account.withdrawal_count == 2

def test_non_zero_initial_deposit(db: Session):
    """
    Ensure value error is raised for initial deposit 0.
    """
    customer = create_test_customer(db)
    with pytest.raises(ValueError):
        create_account(
            db, customer_id=customer.id, initial_deposit=0,
            account_type='savings', count=0 )

def test_balance_for_non_existing_customer(db: Session):
    """
    Ensure value error is raised for non existing cutomer.
    """
    with pytest.raises(ValueError):
        get_balance( db, account_id=-1 )

def test_get_account_by_customer(db: Session):
    """
    Ensure ValueError is raised if a non-existent customer's accounts are fetched.
    """
    with pytest.raises(ValueError):
        get_accounts_by_customer( db, customer_id=-1 )

def test_account_of_existing_customer(db: Session):
    """
    Ensure existing customers accounts are retreived.
    """
    customer = create_test_customer(db)
    accounts = get_accounts_by_customer( db, customer_id=customer.id )
    assert isinstance(accounts, list)