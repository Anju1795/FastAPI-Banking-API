# Architecture & Design Decisions

This document explains the architectural and technical decisions made when building the Banking API case study.

## 1. Framework & Libraries

- **Python 3.12.3**
- **FastAPI** – High-performance API framework.
- **Pydantic** – Data validation and serialization.
- **SQLAlchemy ORM** – ORM for database interaction.
- **Uvicorn** - Easiest way to run applications.
- **Pytest** – Unit testing.

## 2. Project Structure

app/
├── miscellaneous/
│ ├── delete_data.py
│ ├── prepopulate_data.py
│ ├── start_up.py
├── routes/
│ ├── accounts.py
│ ├── authentication.py
│ ├── customers.py
│ ├── deposit_withdrawal.py
│ ├── loans.py
│ ├── transactions.py
├── services/
│ ├── account_services.py
│ ├── customer_services.py
│ ├── deposit_withdraw_service.py
│ ├── loan_services.py
│ ├── transfer_service.py
├── setups/
│ ├── db_setup.py
│ ├── model_setup.py
│ ├── schema_setup.py
├── main.py
documentation/
├── api_reference.md
├── design_decisions.md
├── production.md
├── project_run.md
├── READ.md
├── scaling.md
├── testing.md
├── troubleshooting.md
tests/
├── test_account_services.py
├── test_customer_services.py
├── test_deposit_withdraw_services.py
├── test_loan_services.py
├── test_transfer_services.py

I chose **FastAPI** because:
- Excellent request validation using Pydantic schemas
- Automatic API documentation (Swagger / ReDoc)
- High performance (ASGI)
- Clean dependency injection system
- Very suitable for microservices and modern Python APIs

# Architecture

I followed a **Service Layer architecture**:

### Routers
Handle:
- HTTP method
- Request parsing
- Response formatting
- No business logic

###  Services
Contain all business rules:
- Customers logic
- Accounts logic
- Transfers
- Deposits / Withdrawals
- Loans

###  Schemas
Pydantic models for request/response validation.

###  Models
SQLAlchemy ORM mapping for persistence.

#  Database

I used **SQLAlchemy ORM** because:
- Widely used and proven  
- Supports transactions  
- Works well with FastAPI  
- Easy to test using in-memory SQLite  

#  Testing Strategy

I wrote **unit tests** for business logic:
- Business rules are the highest priority to verify  

I used:
- Pytest fixtures  
- Fresh in-memory DB per test 

# Business Logic Rules

### Test customer creation/ duplicate customer check
### Test account creation for existing and non existing customer
### Transfer to same account and fixed account restrictions
### Age-based restrictions
- Under 18 : cannot open current or fixed accounts.
### Fixed Deposit restrictions
- Cannot transfer, withdraw or deposit.
### Savings withdrawal limit
- Max 5 withdrawals per day.
### Loan approval rules
Loan rejected if:
- Age < 18  
- Monthly income below threshold  
- Existing loan too high  
- Loan amount too large  
###  Loan repayment
- Can repay only approved loans  
- Loan closes automatically when pending_amount hits 0  

I designed these rules for realism and clarity.

# Authentication Decision

Current system:
- OAuth2PasswordRequestForm: Username/password