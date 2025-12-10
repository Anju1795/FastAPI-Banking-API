import pytest
from sqlalchemy.orm import Session
from datetime import datetime
from app.services import loan_services
from app.setups import model_setup


# Helper: create a test customer
def create_test_customer(db: Session, age=25, monthly_income=2000, existing_loan_amount=0):
    customer = model_setup.Customer(
        name=f"Test Customer {datetime.now().timestamp()}",
        age=age,
        monthly_income=monthly_income,
        existing_loan_amount=existing_loan_amount,
        address="Test Street"
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


def test_create_loan_success(db: Session):
    customer = create_test_customer(db)
    loan_request = type("LoanRequest", (), {
        "customer_id": customer.id,
        "amount": 5000,
        "interest_rate": 5.0
    })()
    loan = loan_services.create_loan(db, loan_request)

    assert loan.customer_id == customer.id
    assert loan.amount == 5000
    assert loan.status == "pending"
    assert loan.amount_pending == 5000


def test_approve_loan_success(db: Session):
    customer = create_test_customer(db)
    loan_request = type("LoanRequest", (), {"customer_id": customer.id, "amount": 5000, "interest_rate": 5.0})()
    loan = loan_services.create_loan(db, loan_request)

    approved_loan = loan_services.approve_loan(db, loan.id)
    assert approved_loan.status == "APPROVED"
    updated_customer = db.query(model_setup.Customer).get(customer.id)
    assert updated_customer.existing_loan_amount == 5000


@pytest.mark.parametrize(
    "age,monthly_income,existing_loan_amount,error_message",
    [
        (17, 2000, 0, "under 18"),
        (25, 500, 0, "monthly income"),
        (25, 2000, 15000, "existing loan")
    ]
)
def test_approve_loan_rejects_invalid_customers(db: Session, age, monthly_income, existing_loan_amount, error_message):
    customer = create_test_customer(db, age=age, monthly_income=monthly_income, existing_loan_amount=existing_loan_amount)
    loan_request = type("LoanRequest", (), {"customer_id": customer.id, "amount": 5000, "interest_rate": 5.0})()
    loan = loan_services.create_loan(db, loan_request)

    with pytest.raises(ValueError) as exc:
        loan_services.approve_loan(db, loan.id)
    assert error_message in str(exc.value).lower()


def test_update_loan_repayment(db: Session):
    customer = create_test_customer(db)
    loan_request = type("LoanRequest", (), {"customer_id": customer.id, "amount": 5000, "interest_rate": 5.0})()
    loan = loan_services.create_loan(db, loan_request)
    loan_services.approve_loan(db, loan.id)

    # repay partially
    updated_loan = loan_services.update_loan(db, loan.id, repay_amount=2000)
    assert updated_loan.amount_pending == 3000
    assert updated_loan.status == "APPROVED"

    # repay remaining
    updated_loan = loan_services.update_loan(db, loan.id, repay_amount=3000)
    assert updated_loan.amount_pending == 0
    assert updated_loan.status == "CLOSED"


def test_update_loan_errors(db: Session):
    customer = create_test_customer(db)
    loan_request = type("LoanRequest", (), {"customer_id": customer.id, "amount": 5000, "interest_rate": 5.0})()
    loan = loan_services.create_loan(db, loan_request)

    # Not approved yet
    with pytest.raises(ValueError):
        loan_services.update_loan(db, loan.id, repay_amount=1000)

    loan_services.approve_loan(db, loan.id)

    # Invalid repayment amounts
    with pytest.raises(ValueError):
        loan_services.update_loan(db, loan.id, repay_amount=-100)
    with pytest.raises(ValueError):
        loan_services.update_loan(db, loan.id, repay_amount=6000)  # more than pending
