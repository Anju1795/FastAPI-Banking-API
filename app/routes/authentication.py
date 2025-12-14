from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import Dict

from app.setups import db_setup, model_setup
from app.miscellaneous.logger_setup import setup_logger

# Configure logger
logger = setup_logger(__name__, log_file=r'logs\bank_app.log')

router = APIRouter(prefix="/auth", tags=["Auth"])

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

@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
) -> Dict[str, str]:
    """
    Authenticate a user and return a token.
    This endpoint simulates a simple "username + password" check
    and returns a dummy token for demonstration purposes.
    Args:
        form_data (OAuth2PasswordRequestForm):
            Includes username and password fields from the form request.
        db (Session): Active database session.
    Returns:
        dict: Dictionary containing an access token and token type.
    Raises:
        HTTPException:
            - 400: If username doesn't exist or password is incorrect.
    """
    logger.info("Login attempt | username=%s", form_data.username)
    user = (
        db.query(model_setup.User)
        .filter(model_setup.User.username == form_data.username)
        .first()
    )
    # Validate credentials
    if not user or user.password != form_data.password:
        logger.error("Login failed | username=%s", form_data.username)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid username or password"
        )
    # Return dummy token (replace with JWT in real systems)
    return {
        "access_token": f"token-for-{user.username}",
        "token_type": "bearer"
    }