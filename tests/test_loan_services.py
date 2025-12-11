import pytest
from sqlalchemy.orm import Session
from datetime import datetime
from app.services import loan_services
from app.setups import model_setup

def create_test_customer( db: Session, age: int = 25,
    monthly_income: float = 2000, existing_loan_amount: float = 0 ) -> model_setup.Customer:
    """
    Helper function to create a temporary Customer for testing.
    Args:
        db (Session): SQLAlchemy test session.
        age (int): Customer age.
        monthly_income (float): Monthly income.
        existing_loan_amount (float): Current loan amount.
    Returns:
        Customer: Newly created customer instance.
    """
    customer = model_setup.Customer(
        name=f"Test Customer {datetime.now().timestamp()}",
        age=age, monthly_income=monthly_income,
        existing_loan_amount=existing_loan_amount, address="Test Street" )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer

def create_fake_loan_request(customer_id: int, amount: float, interest_rate: float):
    """
    Creates a lightweight dummy object to simulate a loan request.
    Args:
        customer_id (int): Customer requesting loan.
        amount (float): Loan amount.
        interest_rate (float): Interest rate.
    Returns:
        object: Anonymous object simulating Pydantic schema.
    """
    return type(
        "LoanRequest",
        (),
        {
            "customer_id": customer_id,
            "amount": amount,
            "interest_rate": interest_rate
        }
    )()

def test_create_loan_customer_non_existent(db: Session):
    """
    Test creating loan for non existing customer raise value error
    """
    customer_id=-1
    loan_request = create_fake_loan_request(customer_id, 5000, 5.0)
    with pytest.raises(ValueError):
        loan_services.create_loan(db, loan_request)
    
def test_create_loan_success(db: Session):
    """
    Test that a loan is successfully created for a valid customer.
    """
    customer = create_test_customer(db)
    loan_request = create_fake_loan_request(customer.id, 5000, 5.0)
    loan = loan_services.create_loan(db, loan_request)
    assert loan.customer_id == customer.id
    assert loan.amount == 5000
    assert loan.status == "pending"
    assert loan.amount_pending == 5000

def test_approve_loan_success(db: Session):
    """
    Test that a loan is approved correctly and customer loan amount updates.
    """
    customer = create_test_customer(db)
    loan_request = create_fake_loan_request(customer.id, 5000, 5.0)
    loan = loan_services.create_loan(db, loan_request)
    approved = loan_services.approve_loan(db, loan.id)
    assert approved.status == "APPROVED"
    updated_customer = db.query(model_setup.Customer).get(customer.id)
    assert updated_customer.existing_loan_amount == 5000

@pytest.mark.parametrize(
    "age,monthly_income,existing_loan_amount,error_message",
    [
        (17, 2000, 0, "under 18"),       # Age restriction
        (25, 500, 0, "monthly income"),  # Low income
        (25, 2000, 15000, "existing loan"),  # Too much existing loan
        (25, 2000, 1000, "maximum")  # Big loan request
    ]
)
def test_approve_loan_rejects_invalid_customers(
    db: Session,
    age: int,
    monthly_income: float,
    existing_loan_amount: float,
    error_message: str
):
    """
    Parametrized test to verify multiple loan approval rejection scenarios.
    """
    customer = create_test_customer( db, age=age, monthly_income=monthly_income, existing_loan_amount=existing_loan_amount)
    loan_request = create_fake_loan_request(customer.id, 5000000, 5.0)
    loan = loan_services.create_loan(db, loan_request)
    with pytest.raises(ValueError) as exc:
        loan_services.approve_loan(db, loan.id)
    assert error_message in str(exc.value).lower()

def test_update_loan_repayment(db: Session):
    """
    Test that loan repayment updates the pending amount and closes loan when fully repaid.
    """
    customer = create_test_customer(db)
    loan_request = create_fake_loan_request(customer.id, 5000, 5.0)
    loan = loan_services.create_loan(db, loan_request)
    loan_services.approve_loan(db, loan.id)
    # First repayment
    updated_loan = loan_services.update_loan(db, loan.id, repay_amount=2000)
    assert updated_loan.amount_pending == 3000
    assert updated_loan.status == "APPROVED"
    # Final repayment
    updated_loan = loan_services.update_loan(db, loan.id, repay_amount=3000)
    assert updated_loan.amount_pending == 0
    assert updated_loan.status == "CLOSED"

def test_update_loan_errors(db: Session):
    """
    Test update_loan rejection cases:
    - Repayment before approval
    - Negative repayment
    - Repayment greater than remaining balance
    """
    customer = create_test_customer(db)
    loan_request = create_fake_loan_request(customer.id, 5000, 5.0)
    loan = loan_services.create_loan(db, loan_request)
    # Attempt repayment before loan approval
    with pytest.raises(ValueError):
        loan_services.update_loan(db, loan.id, repay_amount=1000)
    loan_services.approve_loan(db, loan.id)
    # Invalid repayment values
    with pytest.raises(ValueError):
        loan_services.update_loan(db, loan.id, repay_amount=-100)
    with pytest.raises(ValueError):
        loan_services.update_loan(db, loan.id, repay_amount=6000)  # greater than pending