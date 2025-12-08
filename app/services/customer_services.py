# services/customer_service.py
from sqlalchemy.orm import Session
from app.setups import model_setup

def create_customer(db: Session, name: str):
    customer = model_setup.Customer(name=name)
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer

def get_customers(db: Session):
    return db.query(model_setup.Customer).all()
