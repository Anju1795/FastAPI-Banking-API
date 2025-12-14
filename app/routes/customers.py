from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordBearer
from typing import List

from app.setups import schema_setup, db_setup
from app.services import customer_services 
from app.miscellaneous.logger_setup import setup_logger

# Configure logger
logger = setup_logger(__name__, log_file=r'logs\bank_app.log')

# ROUTER SETUP
router = APIRouter(prefix="/customers", tags=["Customers"])

# OAuth2 token scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def protected_route(token: str = Depends(oauth2_scheme)) -> str:
    """
    Simple token validation dependency.
    Args:
        token (str): OAuth2 token from request header.
    Returns:
        str: Returns the token if present.
    Raises:
        HTTPException: 401 Unauthorized if token is missing.
    """
    if not token:
        logger.error("Unauthorized access attempt to customer endpoints")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized"
        )
    logger.info("Authorized access")  
    return token

def get_db() -> Session:
    """
    Dependency to provide a database session.
    Yields:
        Session: SQLAlchemy session object.
    """
    db = db_setup.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ROUTES

@router.post(
    "/",
    dependencies=[Depends(protected_route)],
    response_model=schema_setup.CustomerResponse
)
def create_customer(
    customer: schema_setup.CustomerCreate,
    db: Session = Depends(get_db)
) -> schema_setup.CustomerResponse:
    """
    Create a new customer. Delegates all business logic and validation to the service layer.
    Args:
        customer (CustomerCreate): Customer creation data (name, age, income, etc.)
        db (Session): Database session.
    Returns:
        CustomerResponse: Created customer with ID and details.
    """
    try:
        return customer_services.create_customer(db=db, customer_data=customer)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get(
    "/",
    dependencies=[Depends(protected_route)],
    response_model=List[schema_setup.CustomerResponse]
)
def list_customers(db: Session = Depends(get_db)) -> List[schema_setup.CustomerResponse]:
    """
    List all customers. Delegates data fetching to the service layer.
    Args:
        db (Session): Database session.
    Returns:
        List[CustomerResponse]: List of all customers.
    """
    return customer_services.get_customers(db=db)