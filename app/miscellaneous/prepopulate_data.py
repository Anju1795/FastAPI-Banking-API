import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent.parent))
from sqlalchemy.orm import Session
from app.setups.db_setup import Base, engine, SessionLocal
from app.setups import model_setup

# Predefined customer data
customers_data = [
    {"id": 1, "name": "Arisha Barron"},
    {"id": 2, "name": "Branden Gibson"},
    {"id": 3, "name": "Rhonda Church"},
    {"id": 4, "name": "Georgina Hazel"}
]

def main():
    # Create tables if they don't exist
    Base.metadata.create_all(bind=engine)

    # Open DB session
    db: Session = SessionLocal()

    try:
        for cust in customers_data:
            # Check if customer already exists
            existing = db.query(model_setup.Customer).filter_by(id=cust["id"]).first()
            if not existing:
                customer = model_setup.Customer(name=cust["name"])
                db.add(customer)

        db.commit()
        print("Customers pre-populated successfully.")
    finally:
        db.close()

if __name__ == "__main__":
    main()
