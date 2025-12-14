from sqlalchemy.orm import Session
from app.setups import model_setup, schema_setup
from datetime import datetime

def create_loan(db: Session, data: schema_setup.LoanRequest) -> model_setup.Loans:
    """
    Create a new loan request for a customer.
    Args:
        db (Session): SQLAlchemy database session.
        data (LoanRequest): Pydantic schema containing customer_id, amount, and interest_rate.
    Returns:
        Loans: Newly created loan object.
    Raises:
        ValueError: If the customer does not exist.
    """
    customer = db.query(model_setup.Customer).filter(
        model_setup.Customer.id == data.customer_id
    ).first()
    if not customer:
        raise ValueError("Customer not found")
    loan = model_setup.Loans(
        customer_id=data.customer_id,
        amount=data.amount,
        interest_rate=data.interest_rate,
        status="pending",
        amount_pending=data.amount,
        created_at=datetime.now()
    )
    db.add(loan)
    db.commit()
    db.refresh(loan)
    return loan

def approve_loan(db: Session, loan_id: int) -> model_setup.Loans:
    """
    Approve a loan based on business rules. Updates customer and loan records.
    Args:
        db (Session): SQLAlchemy database session.
        loan_id (int): ID of the loan to approve.
    Returns:
        Loans: Approved loan object.
    Raises:
        ValueError: If loan not found or customer does not meet approval criteria:
                    - Customer under 18, Monthly income < 1000, Existing loan amount > 10000
    """
    loan = db.query(model_setup.Loans).filter(
        model_setup.Loans.id == loan_id
    ).first()
    if not loan:
        raise ValueError("Loan not found")
    customer = db.query(model_setup.Customer).filter(
        model_setup.Customer.id == loan.customer_id
    ).first()
    # Business rules
    if customer.age < 18:
        loan.status = "REJECTED"
        loan.closed_at = datetime.now()
        db.commit()
        raise ValueError("Customer is under 18 years old.")
    if customer.monthly_income < 1000:
        loan.status = "REJECTED"
        loan.closed_at = datetime.now()
        db.commit()
        raise ValueError("Minimum monthly income is less than 1000.")
    if customer.existing_loan_amount > 10000:
        loan.status = "REJECTED"
        loan.closed_at = datetime.now()
        db.commit()
        raise ValueError("Existing loan amount exceeds the limit.")
    if loan.amount > 1000000:
        loan.status = "REJECTED"
        loan.closed_at = datetime.now()
        db.commit()
        raise ValueError("Maximum available loan amount is 1000000.")
    # Approve loan
    customer.existing_loan_amount += loan.amount
    loan.status = "APPROVED"
    db.commit()
    db.refresh(loan)
    return loan

def update_loan(db: Session, loan_id: int, repay_amount: float) -> model_setup.Loans:
    """
    Repay a loan partially or fully. Updates loan amount pending and closes loan if fully repaid.
    Args:
        db (Session): SQLAlchemy database session.
        loan_id (int): ID of the loan to update.
        repay_amount (float): Amount being repaid.
    Returns:
        Loans: Updated loan object.
    Raises:
        ValueError: If loan not found, not approved, repay_amount <= 0, or repayment exceeds outstanding amount.
    """
    loan = db.query(model_setup.Loans).filter(
        model_setup.Loans.id == loan_id).first()
    customer = db.query(model_setup.Customer).filter(
        model_setup.Customer.id == loan.customer_id
    ).first()
    if not loan:
        raise ValueError("Loan not found")
    if loan.status != "APPROVED":
        raise ValueError("Only approved loans can be repaid")
    if repay_amount <= 0:
        raise ValueError("Repayment amount must be greater than 0")
    if repay_amount > loan.amount_pending:
        raise ValueError("Repayment exceeds outstanding loan amount.")
    # Deduct repayment
    loan.amount_pending -= repay_amount
    customer.existing_loan_amount -= loan.amount
    # Close loan if fully repaid
    if loan.amount_pending == 0:
        loan.status = "CLOSED"
        loan.closed_at = datetime.now()
    db.commit()
    db.refresh(loan)
    return loan

def get_loans(db: Session) -> list[model_setup.Loans]:
    """
    Fetch all loans from the database.
    Args:
        db (Session): SQLAlchemy database session.
    Returns:
        List[Loans]: List of all loans.
    """
    return db.query(model_setup.Loans).all()