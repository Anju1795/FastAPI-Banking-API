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

ReDoc → http://127.0.0.1:8000/redoc