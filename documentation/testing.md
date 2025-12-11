# 🧪 Testing

## Unit Tests

- `tests/` folder contains unit tests for:
  - Account creation rules
  - Deposits & withdrawals
  - Transfers
  - Loans (create, approve, repay)

## Running Tests

```bash
pytest -v

This uses an in-memory SQLite database for isolation and reliability.