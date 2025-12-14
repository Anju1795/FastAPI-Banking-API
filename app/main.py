import sys
from pathlib import Path
from fastapi import FastAPI

# Add current directory to sys.path
sys.path.append(Path(__file__).parent)

# Import database setup and startup routines
from app.setups.db_setup import Base, engine
from app.miscellaneous.start_up import init_app

# Import API routers
from app.routes import authentication, accounts, transactions, customers, loans
from app.miscellaneous.logger_setup import setup_logger

# Configure logger
logger = setup_logger(__name__, log_file= r'logs\bank_app.log')

"""
This is the entry point for the Bank API FastAPI application. 
Responsibilities:
- Initialize the FastAPI app with metadata.
- Create all database tables if they do not exist.
- Include routers for authentication, customers, accounts, transactions, and loans.
- Run startup routines.
"""
logger.info('Initializing Banking API app.')
# Database setup
# Create all tables in the database
Base.metadata.create_all(bind=engine)

# FastAPI app initialization
app = FastAPI(title="Bank API",
    description="API for managing customers, accounts, loans, and transactions in a banking system.",
    version="1.0.0"
)

# Router registration
# Authentication endpoints
app.include_router(authentication.router)

# Customer-related endpoints
app.include_router(customers.router)

# Account-related endpoints
app.include_router(accounts.router)

# Transactions endpoints
app.include_router(transactions.router)

# Loan endpoints
app.include_router(loans.router)

# Initialize the application with default data or settings
init_app()
logger.info('Banking API app initialized successfully.')