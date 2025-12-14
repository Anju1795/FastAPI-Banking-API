# services/customer_service.py
from typing import List
from sqlalchemy.orm import Session
from app.setups import model_setup, schema_setup
from app.miscellaneous.logger_setup import setup_logger
logger = setup_logger(__name__, log_file=r'logs\bank_app.log')

def create_customer(
    db: Session, 
    customer_data: schema_setup.CustomerCreate
) -> model_setup.Customer:
    """
    Create a new customer in the database.
    Args:
        db (Session): SQLAlchemy database session.
        customer_data (schema_setup.CustomerCreate): Pydantic schema containing
            the customer details such as name, age, monthly income, address, 
            and existing loan amount.
    Returns:
        model_setup.Customer: The newly created Customer object with ID.
    Raises:
        ValueError: Can be raised by SQLAlchemy if constraints are violated,
    """
    try:
        existing = db.query(model_setup.Customer).filter(
            model_setup.Customer.name == customer_data.name,
            model_setup.Customer.address == customer_data.address
        ).first()

        if existing:
            logger.error( "Customer creation failed: Customer with name '%s' and address '%s' already exists",
                    customer_data.name, customer_data.address )
            raise ValueError("Customer with this name and address already exists")

        # Initialize a new Customer object
        new_customer = model_setup.Customer(
            name=customer_data.name,
            age=customer_data.age,
            monthly_income=customer_data.monthly_income,
            address=customer_data.address,
            existing_loan_amount=customer_data.existing_loan_amount
        )

        # Add the customer to the session and commit the transaction
        db.add(new_customer)
        db.commit()
        db.refresh(new_customer) 
        logger.info("Customer created successfully | name='%s', address='%s', age=%s",
                new_customer.name, new_customer.address, new_customer.age)

        return new_customer
    except Exception as e:
        logger.exception(
            "Unexpected error during customer creation: %s", str(e)
        )
        raise

def get_customers(db: Session) -> List[model_setup.Customer]:
    """
    Retrieve all customers from the database.
    Args:
        db (Session): SQLAlchemy database session.
    Returns:
        List[model_setup.Customer]: List of Customer objects.
    """
    try:
        customers = db.query(model_setup.Customer).all()
        logger.info("Fetched %s customers from database", len(customers))
        return customers
    except Exception as e:
        logger.exception("Failed to fetch customers: %s", str(e))
        raise