from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from datetime import datetime, date
from typing import Optional, List, Dict
from app.setups import db_setup, schema_setup, model_setup
import app.services.account_services as account_services
import app.services.transfer_service as transfer_services
from app.miscellaneous.logger_setup import setup_logger

# Configure logger
logger = setup_logger(__name__, log_file= r'logs\bank_app.log')

# OAuth2 token scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def protected_route(token: str = Depends(oauth2_scheme)) -> str:
    """
    Dummy token validation function for demo purposes.
    Args:
        token (str): OAuth2 token provided in request header.
    Returns:
        str: Returns token if valid.
    Raises:
        HTTPException: 401 if token is missing or invalid.
    """
    if not token:
        logger.error("Unauthorized access attempt without token.")
        raise HTTPException( status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized" )
    logger.info("Authorised access")
    return token

# Initialize router
router = APIRouter(prefix="/accounts", tags=["Accounts"])
def get_db() -> Session:
    """
    Dependency to provide SQLAlchemy session.
    Yields:
        Session: Database session
    """
    db = db_setup.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/",  dependencies=[Depends(protected_route)],  response_model=schema_setup.AccountResponse)
def create_account( account: schema_setup.AccountCreate,
    db: Session = Depends(get_db) ) -> model_setup.Account:
    """
    Create a new account for a customer.
    Args:
        account (AccountCreate): Customer ID, account type, initial deposit, withdrawal count.
        db (Session): Database session.
    Returns:
        Account: Created account object.
    Raises:
        HTTPException: 400 if business rules are violated (e.g., underage restrictions).
    """
    try:
        logger.info("POST /accounts called | customer_id=%s, account_type=%s", account.customer_id, account.account_type)
        acc = account_services.create_account( db=db, initial_deposit=account.initial_deposit,
            account_type=account.account_type, count=account.withdrawal_count, customer_id=account.customer_id )
        return acc
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{account_id}/statement", response_model=List[schema_setup.TransactionResponse])
def account_statement( account_id: int,
    from_date: Optional[date] = Query(None, description="Start date for transactions"),
    to_date: Optional[date] = Query(None, description="End date for transactions"),
    db: Session = Depends(get_db) ) -> List[model_setup.Transactions]:
    """
    Get the transaction statement for an account, optionally filtered by date range.
    Args:
        account_id (int): ID of the account.
        from_date (date, optional): Start date filter.
        to_date (date, optional): End date filter.
        db (Session): Database session.
    Returns:
        List[Transactions]: List of transactions for the account.
    """
    logger.info("GET /accounts/%s/statement called | from_date=%s, to_date=%s", account_id, from_date, to_date)
    try:
        query = db.query(model_setup.Transactions).filter(
            model_setup.Transactions.account_id == account_id)
        if from_date:
            from_datetime = datetime.combine(from_date, datetime.min.time())
            query = query.filter(model_setup.Transactions.timestamp >= from_datetime) 
        if to_date:
            to_datetime = datetime.combine(to_date, datetime.max.time())
            query = query.filter(model_setup.Transactions.timestamp <= to_datetime)
        results = query.order_by(model_setup.Transactions.timestamp.desc()).all()
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal Server Error")

@router.get("/customer/{customer_id}/", dependencies=[Depends(protected_route)], response_model=List[schema_setup.AccountWithCustomerResponse])
def get_accounts_by_customer( customer_id: int, db: Session = Depends(get_db) ) -> List[Dict]:
    """
    Retrieve all accounts for a given customer.
    Args:
        customer_id (int): Customer ID.
        db (Session): Database session.
    Returns:
        List[dict]: List of account details including customer name.
    Raises:
        HTTPException: 404 if no accounts exist for the customer.
    """
    logger.info("GET /accounts/customer/%s called", customer_id)
    try:
        accounts = account_services.get_accounts_by_customer(db, customer_id)
        return [{
            "id": acc.id, "customer_id": acc.customer_id, "customer_name": acc.owner.name, 
            "account_type": acc.account_type, "balance": acc.balance } for acc in accounts]
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{account_id}/balance", dependencies=[Depends(protected_route)])
def get_balance( account_id: int, db: Session = Depends(get_db) ) -> Dict[str, float]:
    """
    Retrieve the balance for a specific account.
    Args:
        account_id (int): Account ID.
        db (Session): Database session.
    Returns:
        dict: Dictionary containing balance.
    Raises:
        HTTPException: 404 if account not found.
    """
    logger.info("GET /accounts/%s/balance called", account_id)
    try:
        balance = account_services.get_balance(db, account_id)
        return {"balance": balance}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{account_id}/transactions", dependencies=[Depends(protected_route)], response_model=List[schema_setup.TransactionResponse])
def get_transfer_history( account_id: int, db: Session = Depends(get_db) ) -> List[model_setup.Transactions]:
    """
    Get all transactions for a given account.
    Args:
        account_id (int): Account ID.
        db (Session): Database session.
    Returns:
        List[Transactions]: List of transactions for the account.
    """
    logger.info("GET /accounts/%s/transactions called", account_id)
    try:
        return transfer_services.get_transactions(db, account_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))