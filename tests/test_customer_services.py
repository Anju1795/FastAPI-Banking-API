import pytest
from sqlalchemy.orm import Session
from app.services import customer_services
from app.setups import model_setup, schema_setup


def create_test_customer_data(name="Test User", age=25, monthly_income=2000,
                              address="Test Address", existing_loan_amount=0):
    return schema_setup.CustomerCreate(
        name=name,
        age=age,
        monthly_income=monthly_income,
        address=address,
        existing_loan_amount=existing_loan_amount
    )


def test_create_customer(db: Session):
    # Arrange
    customer_data = create_test_customer_data()

    # Act
    new_customer = customer_services.create_customer(db, customer_data)

    # Assert
    assert new_customer.id is not None
    assert new_customer.name == customer_data.name
    assert new_customer.age == customer_data.age
    assert new_customer.monthly_income == customer_data.monthly_income
    assert new_customer.address == customer_data.address
    assert new_customer.existing_loan_amount == customer_data.existing_loan_amount


def test_get_customers(db: Session):
    # Arrange: create multiple customers
    customer1 = customer_services.create_customer(db, create_test_customer_data(name="Alice"))
    customer2 = customer_services.create_customer(db, create_test_customer_data(name="Bob"))

    # Act
    customers = customer_services.get_customers(db)

    # Assert
    assert len(customers) == 2
    assert customers[0].name == "Alice"
    assert customers[1].name == "Bob"
