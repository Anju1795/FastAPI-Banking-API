from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.setups import db_setup, schema_setup
import app.services.transfer_service as transfer_service
import app.services.deposit_withdraw_service as deposit_withdraw_service
from app.miscellaneous.logger_setup import setup_logger

# Configure logger
logger = setup_logger(__name__, log_file=r'logs\bank_app.log')

router = APIRouter(prefix="/transactions", tags=["Transactions"])

# OAuth2 authentication scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def protected_route(token: str = Depends(oauth2_scheme)) -> str:
    """
    Simple token authentication dependency.
    Args:
        token (str): OAuth2 bearer token.
    Returns:
        str: The validated token.
    Raises:
        HTTPException: 401 if token is missing or invalid.
    """
    if not token:
        logger.error("Unauthorized access attempt to transactions endpoint")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")
    logger.info("Authorized access")
    return token

def get_db() -> Session:
    """
    Provides a SQLAlchemy database session.
    Yields:
        Session: Active DB connection.
    Ensures:
        Session is closed after the request.
    """
    db = db_setup.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Routes
@router.post(
    "/{from_account_id}/transfer/{to_account_id}",
    dependencies=[Depends(protected_route)],
    response_model=schema_setup.TransferResponse
)
def transfer( transfer: schema_setup.TransferCreate,
    db: Session = Depends(get_db) ) -> schema_setup.TransferResponse:
    """
    Transfer money between two accounts.
    Args:
        transfer (TransferCreate): Input containing from_account_id, to_account_id, amount.
        db (Session): Database session.
    Returns:
        TransferResponse: The completed transfer transaction.
    Raises:
        HTTPException: 400 if:
            - Either account does not exist
            - Insufficient balance
            - Transfer rules are violated (e.g., same account)
    """
    try:
        return transfer_service.create_transfer(db, transfer.from_account_id, transfer.to_account_id, transfer.amount)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    
@router.post(
    "/{account_id}/deposit",
    dependencies=[Depends(protected_route)],
    response_model=schema_setup.DepositResponse
)
def deposit( deposit: schema_setup.DepositCreate,
    db: Session = Depends(get_db) ) -> schema_setup.DepositResponse:
    """
    Deposit funds into an account.
    Args:
        deposit (DepositCreate): Account ID and amount to deposit.
        db (Session): Database session.
    Returns:
        DepositResponse: The created deposit transaction.
    Raises:
        HTTPException: 400 if:
            - Account does not exist
            - The account type is fixed deposit (not allowed for normal deposits)
    """
    try:
        return deposit_withdraw_service.create_deposit(db, deposit.account_id, deposit.amount)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@router.post(
    "/{account_id}/withdraw",
    dependencies=[Depends(protected_route)],
    response_model=schema_setup.WithdrawResponse
)
def withdraw( withdraw: schema_setup.WithdrawRequest,
    db: Session = Depends(get_db) ) -> schema_setup.WithdrawResponse:
    """
    Withdraw funds from an account.
    Args:
        withdraw (WithdrawRequest): Account ID and withdrawal amount.
        db (Session): Database session.
    Returns:
        WithdrawResponse: The created withdrawal transaction.
    Raises:
        HTTPException: 400 if:
            - Account does not exist
            - Account type is fixed deposit (not allowed)
            - Savings account exceeded withdrawal limit
            - Insufficient balance
    """
    try:
        return deposit_withdraw_service.create_withdraw(db, withdraw.account_id, withdraw.amount)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))