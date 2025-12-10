from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# Database configuration
# SQLite database URL
DATABASE_URL = "sqlite:///./bank.db"

# SQLAlchemy Engine
engine = create_engine(DATABASE_URL, 
                       connect_args={"check_same_thread": False}
                       )

# SQLAlchemy Session factory
SessionLocal = sessionmaker(autocommit=False, 
                            autoflush=False, 
                            bind=engine)

# Base class for models
Base = declarative_base()

# Create tables
# Import all models here


# Create all tables
# Tables will be created automatically
Base.metadata.create_all(bind=engine)

from app.setups import model_setup
def create_test_user() -> None:
    """
    Create a default admin user if it does not already exist in the database.
    This is useful for development and testing purposes.
    Username: 'admin'
    Password: 'password123'
    """
    db = SessionLocal()
    try:
        # Check if the admin user already exists
        existing = db.query(model_setup.User).filter_by(username="admin").first()
        if not existing:
            # Create default admin user
            user = model_setup.User(username="admin", password="password123")
            db.add(user)
            db.commit()
    finally:
        # close the session to prevent connection leaks
        db.close()