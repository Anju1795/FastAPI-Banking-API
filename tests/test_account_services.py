import pytest
from app.services.account_services import create_account
from app.setups import model_setup



def create_test_customer(db, age=25):
    customer = model_setup.Customer(
        name="Test User",
        age=age,
        address="Test Street",
        monthly_income=3000,
        existing_loan_amount=0
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


# 1. Customer does not exist
def test_create_account_customer_not_exist(db):
    with pytest.raises(ValueError):
        create_account(db, customer_id=999, initial_deposit=100, account_type="savings", count=0)


# 2. Under 18 cannot open current/fixed
@pytest.mark.parametrize("acc_type", ["current", "fixed"])
def test_underage_cannot_open_current_or_fixed(db, acc_type):
    c = create_test_customer(db, age=16)

    with pytest.raises(ValueError):
        create_account(db, customer_id=c.id, initial_deposit=100, account_type=acc_type, count=0)


# 3. Under 18 can open savings
def test_underage_can_open_savings(db):
    c = create_test_customer(db, age=16)

    account = create_account(db, customer_id=c.id, initial_deposit=100, account_type="savings", count=0)

    assert account is not None
    assert account.balance == 100


# 4. Adult can open any account
@pytest.mark.parametrize("acc_type", ["current", "fixed", "savings"])
def test_adult_can_open_any_account(db, acc_type):
    c = create_test_customer(db, age=25)

    account = create_account(db, customer_id=c.id, initial_deposit=200, account_type=acc_type, count=2)

    assert account.account_type == acc_type
    assert account.balance == 200
    assert account.withdrawal_count == 2

