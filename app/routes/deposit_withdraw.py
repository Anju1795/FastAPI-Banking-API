from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordBearer

from app.setups import db_setup, schema_setup
import app.services.deposit_withdraw_service as deposit_service

router = APIRouter(prefix="/deposits", tags=["Deposits"])

# OAuth2 scheme for authentication
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def protected_route(token: str = Depends(oauth2_scheme)) -> str:
    """
    Dependency to validate authentication token.
    Args:
        token (str): OAuth2 bearer token extracted from request.
    Returns:
        str: The validated token.
    Raises:
        HTTPException: 401 Unauthorized if token is missing or invalid.
    """
    if not token: 
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized"
        )
    return token

def get_db() -> Session:
    """
    Dependency to provide a database session.
    Yields:
        Session: SQLAlchemy database session.
    Ensures:
        DB session is properly closed after request.
    """
    db = db_setup.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post(
    "/",
    dependencies=[Depends(protected_route)],
    response_model=schema_setup.DepositResponse
)
def deposit(
    deposit: schema_setup.DepositCreate,
    db: Session = Depends(get_db)
) -> schema_setup.DepositResponse:
    """
    Create a deposit transaction for an account.
    Args:
        deposit (DepositCreate): Input containing account_id and deposit amount.
        db (Session): SQLAlchemy database session.
    Returns:
        DepositResponse: The created deposit transaction.
    Raises:
        HTTPException:
            400 - If deposit business rules fail.
            401 - If authentication fails.
    """
    try:
        # Call service layer
        return deposit_service.create_deposit(
            db=db,
            account_id=deposit.account_id,
            amount=deposit.amount
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )