# routers/customers.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.setups import model_setup, schema_setup, db_setup

router = APIRouter(prefix="/customers", tags=["Customers"])

def get_db():
    db = db_setup.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=schema_setup.CustomerResponse)
def create_customer(customer: schema_setup.CustomerCreate, db: Session = Depends(get_db)):
    new_customer = model_setup.Customer(name=customer.name)
    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)
    return new_customer

@router.get("/", response_model=list[schema_setup.CustomerResponse])
def list_customers(db: Session = Depends(get_db)):
    return db.query(model_setup.Customer).all()
