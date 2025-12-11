# Project Documentation

This project is a internal API for a fake financial institution. It is designed for internal bank staff and exposes functionality for managing customers, accounts, transactions, and loans.

The API is implemented using **FastAPI**, **SQLAlchemy**, and **Pydantic**, following clean architecture principles.  
All business logic is isolated inside service layers, routes contain no domain logic, and all critical business rules are thoroughly unit-tested.

## Contents

- [Running the Project](project_run.md) – Installation, environment setup, and execution.
- [API Reference](api_reference.md) – List of endpoints and request/response formats.
- [Architecture & Design Decisions](design_decisions.md) – Design choices, models, and business logic explanation.
- [Production Readiness](production.md) – Steps needed before deploying to production.
- [Scaling & Performance](scaling.md) – Notes on scalability and improvements.
- [Testing](testing.md) – Unit tests and how to run them.