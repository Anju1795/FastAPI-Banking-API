import pytest
from sqlalchemy.orm import Session
from datetime import datetime
from app.services import deposit_withdraw_service
from app.setups import model_setup


# Helper to create a test account
def create_test_account(db: Session, balance=1000, account_type="savings", withdrawal_count=0):
    account = model_setup.Account(
        customer_id=1,  # assume a dummy customer ID exists
        balance=balance,
        account_type=account_type,
        withdrawal_count=withdrawal_count
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return account


def test_create_deposit_success(db: Session):
    account = create_test_account(db, balance=1000, account_type="savings")

    deposit = deposit_withdraw_service.create_deposit(db, account.id, 500)

    # Check account balance updated
    updated_account = db.query(model_setup.Account).get(account.id)
    assert updated_account.balance == 1500

    # Check transaction record
    assert deposit.account_id == account.id
    assert deposit.amount == 500
    assert deposit.transaction_type == "DEPOSIT"
    assert deposit.direction == "CREDIT"


def test_create_deposit_fixed_account_error(db: Session):
    account = create_test_account(db, account_type="fixed")
    with pytest.raises(ValueError) as exc:
        deposit_withdraw_service.create_deposit(db, account.id, 500)
    assert "fixed deposit" in str(exc.value).lower()


def test_create_withdraw_success(db: Session):
    account = create_test_account(db, balance=1000, account_type="savings", withdrawal_count=0)

    withdraw = deposit_withdraw_service.create_withdraw(db, account.id, 200)

    updated_account = db.query(model_setup.Account).get(account.id)
    assert updated_account.balance == 800
    assert updated_account.withdrawal_count == 1

    assert withdraw.account_id == account.id
    assert withdraw.amount == 200
    assert withdraw.transaction_type == "WITHDRAW"
    assert withdraw.direction == "DEBIT"


def test_create_withdraw_fixed_account_error(db: Session):
    account = create_test_account(db, account_type="fixed")
    with pytest.raises(ValueError) as exc:
        deposit_withdraw_service.create_withdraw(db, account.id, 100)
    assert "fixed deposit" in str(exc.value).lower()


def test_create_withdraw_savings_limit_exceeded(db: Session):
    account = create_test_account(db, account_type="savings", withdrawal_count=5)
    with pytest.raises(ValueError) as exc:
        deposit_withdraw_service.create_withdraw(db, account.id, 100)
    assert "withdrawal limit" in str(exc.value).lower()
