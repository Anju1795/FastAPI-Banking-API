from sqlalchemy.orm import Session
from app.setups import model_setup, schema_setup
from datetime import datetime
from app.miscellaneous.logger_setup import setup_logger
logger = setup_logger(__name__, log_file=r'logs\bank_app.log')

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
    try:
        customer = db.query(model_setup.Customer).filter(
            model_setup.Customer.id == data.customer_id
        ).first()
        if not customer:
            logger.error("Loan creation failed: Customer ID %s not found", data.customer_id)
            raise ValueError("Customer not found")
        loan = model_setup.Loans(
            customer_id=data.customer_id,
            amount=data.amount,
            interest_rate=data.interest_rate,
            status="pending",
            amount_pending=data.amount,
            created_at=datetime.now() )
        db.add(loan)
        db.commit()
        db.refresh(loan)
        logger.info( "Loan created successfully | loan_id=%s, customer_id=%s, amount=%s",
            loan.id, loan.customer_id, loan.amount )
        return loan
    except Exception as e:
        logger.exception("Unexpected error during loan creation for customer ID %s: %s", data.customer_id, str(e))
        raise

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
    try:
        loan = db.query(model_setup.Loans).filter(
            model_setup.Loans.id == loan_id
        ).first()
        if not loan:
            logger.error("Loan approval failed: Loan ID %s not found", loan_id)
            raise ValueError("Loan not found")
        customer = db.query(model_setup.Customer).filter(
            model_setup.Customer.id == loan.customer_id
        ).first()
        # Business rules
        if customer.age < 18:
            loan.status = "REJECTED"
            loan.closed_at = datetime.now()
            db.commit()
            logger.warning("Loan rejected: Customer under 18 | loan_id=%s", loan_id)
            raise ValueError("Customer is under 18 years old.")
        if customer.monthly_income < 1000:
            loan.status = "REJECTED"
            loan.closed_at = datetime.now()
            db.commit()
            logger.warning("Loan rejected: Monthly income < 1000 | loan_id=%s", loan_id)
            raise ValueError("Minimum monthly income is less than 1000.")
        if customer.existing_loan_amount > 10000:
            loan.status = "REJECTED"
            loan.closed_at = datetime.now()
            db.commit()
            logger.warning("Loan rejected: Existing loan > 10000 | loan_id=%s", loan_id)
            raise ValueError("Existing loan amount exceeds the limit.")
        if loan.amount > 1000000:
            loan.status = "REJECTED"
            loan.closed_at = datetime.now()
            db.commit()
            logger.warning("Loan rejected: Amount exceeds 1000000 | loan_id=%s", loan_id)
            raise ValueError("Maximum available loan amount is 1000000.")
        # Approve loan
        customer.existing_loan_amount += loan.amount
        loan.status = "APPROVED"
        db.commit()
        db.refresh(loan)
        logger.info("Loan approved successfully | loan_id=%s, customer_id=%s", loan.id, loan.customer_id)
        return loan
    except Exception as e:
        logger.exception("Unexpected error during loan approval for loan ID %s: %s", loan_id, str(e))
        raise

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
    try:
        loan = db.query(model_setup.Loans).filter(
            model_setup.Loans.id == loan_id).first()
        if not loan:
            logger.error("Loan repayment failed: Loan ID %s not found", loan_id)
            raise ValueError("Loan not found")
        if loan.status != "APPROVED":
            logger.error("Loan repayment failed: Loan ID %s not approved", loan_id)
            raise ValueError("Only approved loans can be repaid")
        if repay_amount <= 0:
            logger.error("Loan repayment failed: Invalid amount %s for loan ID %s", repay_amount, loan_id)
            raise ValueError("Repayment amount must be greater than 0")
        if repay_amount > loan.amount_pending:
            logger.error("Loan repayment failed: Repayment exceeds pending amount for loan ID %s", loan_id)
            raise ValueError("Repayment exceeds outstanding loan amount.")
        customer = db.query(model_setup.Customer).filter(
            model_setup.Customer.id == loan.customer_id
        ).first()
        # Deduct repayment
        loan.amount_pending -= repay_amount
        customer.existing_loan_amount -= repay_amount
        # Close loan if fully repaid
        if loan.amount_pending == 0:
            loan.status = "CLOSED"
            loan.closed_at = datetime.now()
        db.commit()
        db.refresh(loan)
        logger.info( "Loan repayment successful | loan_id=%s, repay_amount=%s, remaining_amount=%s",
            loan_id, repay_amount, loan.amount_pending )
        return loan
    except Exception as e:
        logger.exception("Unexpected error during loan repayment for loan ID %s: %s", loan_id, str(e))
        raise

def get_loans(db: Session) -> list[model_setup.Loans]:
    """
    Fetch all loans from the database.
    Args:
        db (Session): SQLAlchemy database session.
    Returns:
        List[Loans]: List of all loans.
    """
    return db.query(model_setup.Loans).all()