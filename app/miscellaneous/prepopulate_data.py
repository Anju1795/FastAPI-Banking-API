"""
Script to pre-populate the database with initial customer data.

This script:
- Ensures tables exist
- Inserts predefined customers only if they don't already exist
- Commits changes safely
- Closes the session properly

Usage:
    python seed_customers.py
"""

import sys
from pathlib import Path
from sqlalchemy.orm import Session

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from app.setups.db_setup import Base, engine, SessionLocal  # noqa: E402
from app.setups import model_setup  # noqa: E402
from app.miscellaneous.logger_setup import setup_logger

# Configure logger
logger = setup_logger(__name__, log_file= r'logs\bank_app.log')

# Predefined customer seed data
customers_data = [
    {"id": 1, "name": "Arisha Barron", "age": 17, "monthly_income": 1000.0, "address": "unistrasse", "existing_loan_amount": 0.0},
    {"id": 2, "name": "Branden Gibson", "age": 23, "monthly_income": 2000.0, "address": "poststrasse", "existing_loan_amount": 11000.0},
    {"id": 3, "name": "Rhonda Church", "age": 44, "monthly_income": 500.0, "address": "wilheimstrasse", "existing_loan_amount": 500.0},
    {"id": 4, "name": "Georgina Hazel", "age": 53, "monthly_income": 4800.0, "address": "rosenheim", "existing_loan_amount": 0.0}
]

def seed_customers() -> None:
    """
    Insert predefined customer records into the database.
    Behavior:
        - Creates tables if absent
        - Adds each customer only if the ID does not already exist
    Raises:
        Exception: If database operations fail (errors will propagate)
    """
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    logger.info('Prepopulating customer data.')
    try:
        for cust in customers_data:
            # Check if customer already exists
            existing = db.query(model_setup.Customer).filter_by(id=cust["id"]).first()
            if existing:
                continue 

            customer = model_setup.Customer(
                id=cust["id"],
                name=cust["name"],
                age=cust["age"],
                monthly_income=cust["monthly_income"],
                address=cust["address"],
                existing_loan_amount=cust["existing_loan_amount"],
            )
            db.add(customer)
        db.commit()
        logger.info("Customers pre-populated successfully.")
    except Exception as exc:
        db.rollback()
        logger.error(f"Error inserting seed customers: {exc}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed_customers()