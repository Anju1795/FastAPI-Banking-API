#  Testing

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

### Troubleshooting Steps

During development, you needed to recreate your environment.
Here is the safe way to reset everything:

Deactivate
deactivate

Delete the virtual environment
Remove-Item -Recurse -Force .venv

Recreate venv using a specific Python version

(Useful if you have multiple Python versions installed)

py -3.12 -m venv .venv

Activate the new environment
.\.venv\Scripts\activate

Reinstall everything
python --version
pip install --upgrade pip
pip install -r requirements.txt