"""
Utility script to clear all data from the database tables.

This script:
- Connects to the database using SQLAlchemy
- Deletes rows from: transactions → accounts → customers
- Commits changes and closes the session

Usage:
    python clear_db.py
"""

import sys
from pathlib import Path
from sqlalchemy import text
from sqlalchemy.orm import sessionmaker

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from app.setups.db_setup import engine
from app.miscellaneous.logger_setup import setup_logger

# Configure logger
logger = setup_logger(__name__, log_file= r'logs\bank_app.log')

# Create session
SessionLocal = sessionmaker(bind=engine)
session = SessionLocal()

def clear_database() -> None:
    """
    Delete all rows from customers, accounts, and transactions tables.
    Important:
        - Deletion order matters due to foreign keys.
        - Transactions → Accounts → Customers.
    Raises:
        Exception: If database cleanup fails.
    """
    try:
        session.execute(text("DELETE FROM transactions"))
        session.execute(text("DELETE FROM accounts"))
        session.execute(text("DELETE FROM customers"))
        session.commit()
        logger.info("All data cleared!")

    except Exception as e:
        session.rollback()
        logger.error(f"Error while clearing data: {e}")
        raise
    finally:
        session.close()

if __name__ == "__main__":
    clear_database()