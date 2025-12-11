import pytest
from sqlalchemy.orm import Session
from app.services import customer_services
from app.setups import model_setup, schema_setup

def create_test_customer_data(
    name: str = "Test User",
    age: int = 25,
    monthly_income: float = 2000,
    address: str = "Test Address",
    existing_loan_amount: float = 0
) -> schema_setup.CustomerCreate:
    """
    Utility function to create a CustomerCreate schema instance for testing.
    Args:
        name (str): Name of customer.
        age (int): Age of customer.
        monthly_income (float): Monthly income of customer.
        address (str): Address of customer.
        existing_loan_amount (float): Existing loan amount.
    Returns:
        CustomerCreate: Schema object for customer creation.
    """
    return schema_setup.CustomerCreate(
        name=name,
        age=age,
        monthly_income=monthly_income,
        address=address,
        existing_loan_amount=existing_loan_amount
    )

def test_create_customer(db: Session):
    """
    Test that a new customer is successfully created in the database.
    Steps:
    - Arrange: Prepare valid customer creation data.
    - Act: Call service to create customer.
    - Assert: Verify the created customer has correct persisted attributes.
    """
    customer_data = create_test_customer_data()
    new_customer = customer_services.create_customer(db, customer_data)
    assert new_customer.id is not None
    assert new_customer.name == customer_data.name
    assert new_customer.age == customer_data.age
    assert new_customer.monthly_income == customer_data.monthly_income
    assert new_customer.address == customer_data.address
    assert new_customer.existing_loan_amount == customer_data.existing_loan_amount

def test_get_customers(db: Session):
    """
    Test that fetching the list of customers returns all customers in the database.
    Steps:
    - Arrange: Create multiple customers.
    - Act: Retrieve all customers using the service function.
    - Assert: Verify number of customers and names returned.
    """
    # Create multiple customers
    customer1 = customer_services.create_customer(db, create_test_customer_data(name="Alice"))
    customer2 = customer_services.create_customer(db, create_test_customer_data(name="Bob"))

    customers = customer_services.get_customers(db)

    assert len(customers) == 2
    assert customers[0].name == "Alice"
    assert customers[1].name == "Bob"

def test_create_duplicate_customer_raises(db: Session) -> None:
    """
    Test that creating a customer with the same name and address as an existing
    customer raises a ValueError.
    Steps:
    1. Create a customer with specific name and address (should succeed).
    2. Attempt to create another customer with the same name and address.
       Expect a ValueError indicating the customer already exists.
    Args:
        db (Session): SQLAlchemy database session provided by the pytest fixture.
    Raises:
        AssertionError: If the expected ValueError is not raised or the error
        message does not contain "already exists".
    """
    customer_data = schema_setup.CustomerCreate(
        name="John Doe",
        age=30,
        monthly_income=2000,
        address="123 Main St",
        existing_loan_amount=0
    )

    # First creation should succeed
    customer_services.create_customer(db, customer_data)

    # Second creation with same name & address should fail
    with pytest.raises(ValueError) as exc:
        customer_services.create_customer(db, customer_data)

    # Assert the exception message contains expected text
    assert "already exists" in str(exc.value)