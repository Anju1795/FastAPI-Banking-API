from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.setups import db_setup, schema_setup
from app.services import loan_services
from app.miscellaneous.logger_setup import setup_logger

# Configure logger
logger = setup_logger(__name__, log_file=r'logs\bank_app.log')

router = APIRouter(prefix="/loans", tags=["Loans"])

# OAuth2 scheme for authentication
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def protected_route(token: str = Depends(oauth2_scheme)) -> str:
    """
    Authentication dependency.
    Args:
        token (str): OAuth2 bearer token.
    Returns:
        str: Validated token.
    Raises:
        HTTPException: 401 Unauthorized if the token is missing or invalid.
    """
    if not token:
        logger.error("Unauthorized access attempt to loan endpoints")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized" )
    logger.info("Authorized access")  
    return token

def get_db() -> Session:
    """
    Provides a database session.
    Yields:
        Session: SQLAlchemy database session.
    Ensures:
        The session is closed after the request is completed.
    """
    db = db_setup.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Routes
@router.post(
    "/",
    dependencies=[Depends(protected_route)],
    response_model=schema_setup.LoanResponse
)
def create_loan( data: schema_setup.LoanRequest,
    db: Session = Depends(get_db) ) -> schema_setup.LoanResponse:
    """
    Create a new loan request.
    Args:
        data (LoanRequest): Loan creation input (customer_id, loan amount, etc.).
        db (Session): Database session.
    Returns:
        LoanResponse: The created loan.
    Raises:
        HTTPException: 400 if service layer raises ValueError (invalid customer,
                       insufficient data, etc.).
    """
    try:
        return loan_services.create_loan(db, data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.get(
    "/",
    dependencies=[Depends(protected_route)],
    response_model=list[schema_setup.LoanResponse]
)
def list_loans(db: Session = Depends(get_db)) -> list[schema_setup.LoanResponse]:
    """
    Retrieve all loan records.
    Args:
        db (Session): Database session.
    Returns:
        List[LoanResponse]: List of all stored loans.
    """
    loans = loan_services.get_loans(db)
    return loans

@router.post(
    "/{loan_id}/approve",
    dependencies=[Depends(protected_route)],
    response_model=schema_setup.LoanResponse
)
def approve_loan( loan_id: int, db: Session = Depends(get_db)
                ) -> schema_setup.LoanResponse:
    """
    Approve a pending loan.
    Args:
        loan_id (int): ID of the loan to approve.
        db (Session): Database session.
    Returns:
        LoanResponse: Updated loan information after approval.
    Raises:
        HTTPException: 400 if loan does not exist or is already approved/rejected.
    """
    try:
        return loan_services.approve_loan(db, loan_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.post(
    "/{loan_id}/update",
    dependencies=[Depends(protected_route)],
    response_model=schema_setup.LoanResponse
)
def update_loan( loan_id: int, repay_amount: float,
    db: Session = Depends(get_db) ) -> schema_setup.LoanResponse:
    """
    Update an existing loan by applying a repayment.
    Args:
        loan_id (int): The ID of the loan to update.
        repay_amount (float): Amount being repaid.
        db (Session): Database session.
    Returns:
        LoanResponse: Updated loan record.
    Raises:
        HTTPException: 400 if repayment exceeds remaining amount, loan doesn't exist, or service logic fails.
    """
    try:
        return loan_services.update_loan(db, loan_id, repay_amount)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))