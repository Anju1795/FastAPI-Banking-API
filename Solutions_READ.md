 in powershell
 Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
 conda init powershell

python --version                                                                         

Python 3.12.3
Pydantic + FastAPI + SQLAlchemy work fine with Python 3.11 or 3.12.
But DO NOT use Python 3.13 because many packages (like pydantic-core) don’t support it yet.
Step 1: Create venv
python -m venv .venv

Step 2: Activate
.venv\Scripts\Activate.ps1

Step 3: Upgrade pip
pip install --upgrade pip

Step 4: Install requirements
pip install -r requirements.txt


deactivate
Remove-Item -Recurse -Force .venv

py -3.12 -m venv .venv
.\.venv\Scripts\activate
python --version
pip install --upgrade pip
pip install -r requirements.txt
