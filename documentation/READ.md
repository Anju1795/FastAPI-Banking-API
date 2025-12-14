# Project Documentation

This project is a internal API for a fake financial institution. It is designed for internal bank staff and exposes functionality for managing customers, accounts, transactions, and loans.

The API is implemented using **FastAPI**, **SQLAlchemy**, and **Pydantic**, following clean architecture principles.  
All business logic is isolated inside service layers, routes contain no domain logic, and all critical business rules are thoroughly unit-tested.

##  Running the Project

### Prerequisites

- Python 3.11 or 3.12
(Python 3.13 is NOT supported because Pydantic-core does not yet support it.)

- PowerShell
- Git

### Preparing PowerShell

- Some Windows systems block script execution.
- Run this once:
```bash
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

### Create & Activate Virtual Environment

- Create the virtual environment
```bash
python -m venv .venv
```

- Activate
```bash
.venv\Scripts\Activate.ps1
```

### Install Dependencies

- Upgrade pip
```bash
pip install --upgrade pip
```

- Install all required packages
```bash
pip install -r requirements.txt
```

### Run the Project

- After the venv is activated:
```bash
uvicorn app.main:app --reload
```

- Access API Docs

Open your browser:

Swagger UI → http://127.0.0.1:8000/docs

## Contents

- [API Reference](api_reference.md) – List of endpoints and request/response formats.
- [Architecture & Design Decisions](design_decisions.md) – Design choices, models, and business logic explanation.
- [Production Readiness](production_and_scaling.md) – Steps needed before deploying to production. And scalability considerations.
- [Testing](testing_and_troubleshooting.md) – Unit tests and how to run them. Also contains documentation of troubleshooting errors.

## References

- https://docs.sqlalchemy.org/en/20/
- https://fastapi.tiangolo.com/tutorial/
- https://docs.pytest.org/en/stable/
- https://docs.python.org/3/
- https://docs.pydantic.dev/latest/
- https://uvicorn.dev/