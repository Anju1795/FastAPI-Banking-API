import pytest
from sqlalchemy.orm import Session
from datetime import datetime
from app.services import deposit_withdraw_service
from app.setups import model_setup

def create_test_account(
    db: Session,
    balance: float = 1000,
    account_type: str = "savings",
    withdrawal_count: int = 0
) -> model_setup.Account:
    """
    Utility helper to create an Account entry for testing.
    Args:
        db (Session): SQLAlchemy test session.
        balance (float): Initial account balance.
        account_type (str): Type of account ("savings", "current", "fixed").
        withdrawal_count (int): Number of withdrawals already made.
    Returns:
        Account: Newly created account.
    """
    account = model_setup.Account(
        customer_id=1,  # Dummy customer reference for isolated testing
        balance=balance,
        account_type=account_type,
        withdrawal_count=withdrawal_count
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return account

def test_create_deposit_account_not_existing(db: Session):
    """
    Test value error is raised if account does not exist.
    """
    with pytest.raises(ValueError):
        deposit_withdraw_service.create_deposit(db, account_id = -1, amount=100)

def test_create_deposit_success(db: Session):
    """
    Test that a deposit correctly updates balance and records a transaction.
    """
    account = create_test_account(db, balance=1000, account_type="savings")
    deposit = deposit_withdraw_service.create_deposit(db, account.id, 500)
    updated_account = db.query(model_setup.Account).get(account.id)
    assert updated_account.balance == 1500
    assert deposit.account_id == account.id
    assert deposit.amount == 500
    assert deposit.transaction_type == "DEPOSIT"
    assert deposit.direction == "CREDIT"

def test_create_deposit_fixed_account_error(db: Session):
    """
    Test that depositing into a fixed deposit account raises a ValueError.
    """
    account = create_test_account(db, account_type="fixed")
    with pytest.raises(ValueError) as exc:
        deposit_withdraw_service.create_deposit(db, account.id, 500)
    assert "fixed deposit" in str(exc.value).lower()

def test_create_withdraw_success(db: Session):
    """
    Test that a valid withdrawal updates balance, increments withdrawal count,
    and creates a transaction record.
    """
    account = create_test_account(db, balance=1000, account_type="savings")
    withdraw = deposit_withdraw_service.create_withdraw(db, account.id, 200)
    updated_account = db.query(model_setup.Account).get(account.id)
    assert updated_account.balance == 800
    assert updated_account.withdrawal_count == 1
    assert withdraw.account_id == account.id
    assert withdraw.amount == 200
    assert withdraw.transaction_type == "WITHDRAW"
    assert withdraw.direction == "DEBIT"

def test_create_withdraw_fixed_account_error(db: Session):
    """
    Test that withdrawing from a fixed deposit account raises a ValueError.
    """
    account = create_test_account(db, account_type="fixed")
    with pytest.raises(ValueError) as exc:
        deposit_withdraw_service.create_withdraw(db, account.id, 100)
    assert "fixed deposit" in str(exc.value).lower()

def test_create_withdraw_insufficient_balance(db: Session):
    """
    Test that insufficient balance raises a ValueError.
    """
    account = create_test_account(db, balance=0)
    with pytest.raises(ValueError) as exc:
        deposit_withdraw_service.create_withdraw(db, account.id, 100)

def test_create_withdraw_savings_limit_exceeded(db: Session):
    """
    Test that savings accounts exceeding the daily withdrawal limit
    trigger a ValueError.
    """
    # withdrawal_count=5 : already exceeded
    account = create_test_account(db, account_type="savings", withdrawal_count=5)
    with pytest.raises(ValueError) as exc:
        deposit_withdraw_service.create_withdraw(db, account.id, 100)
    assert "withdrawal limit" in str(exc.value).lower()