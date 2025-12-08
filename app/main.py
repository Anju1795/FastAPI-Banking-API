import sys
from pathlib import Path
from fastapi import FastAPI
sys.path.append(Path(__file__).parent)
print(Path(__file__).parent)
from app.setups.db_setup import Base, engine

from app.routes import accounts, transfers

 

# Create tables

Base.metadata.create_all(bind=engine)

 

app = FastAPI(title="Bank API")

 

# Include routers

app.include_router(accounts.router)

app.include_router(transfers.router)