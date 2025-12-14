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
```

This uses an in-memory SQLite database for isolation and reliability.

### Troubleshooting Steps

During development, I faced few issues, which I would like to list here as a documentation.

1. - Python version mismatch

Python 3.13 is NOT supported because Pydantic-core does not yet support it. So python 3.12 was installed.

2. Issues with powershell 

System powershell was blocking script execution which was addressed by running this once:
```bash
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```
3. The environment was needed to recreate because of addition of new dependencies.

Deactivate the envirnment first:
```bash
deactivate
```

Delete the virtual environment
```bash
Remove-Item -Recurse -Force .venv
```

Recreate venv using a specific Python version. Useful because I had multiple Python versions installed
```bash
py -3.12 -m venv .venv
```

Activate the new environment
```bash
.\.venv\Scripts\activate
```

Reinstall all dependencies.
```bash
python --version
pip install --upgrade pip
pip install -r requirements.txt
```

4. Schema changes

While adding new business logics, there was a need for schem updation and hence routers and service logics.

Database ws recreated in such cases for eaasiness.
```bash
Remove-Item .\banking.db
```
The tables were needed to be recreated and repopulated with new data. A script delete_data.py was created for such testings.