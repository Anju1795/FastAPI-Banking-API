from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session
from app.setups import db_setup, schema_setup
import app.services.transfer_service as transfer_service

 

router = APIRouter(prefix="/transfers", tags=["Transfers"])

def get_db():
    db = db_setup.SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/", response_model=schema_setup.TransferResponse)
def transfer(transfer: schema_setup.TransferCreate, db: Session = Depends(get_db)):
    try:
        return transfer_service.create_transfer(
            db,
            transfer.from_account_id,
            transfer.to_account_id,
            transfer.amount
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))