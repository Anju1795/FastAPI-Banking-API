import pytest
from sqlalchemy.orm import Session
from datetime import datetime
from app.setups import model_setup
from app.services import transfer_service

# Helper to create test accounts
def create_test_customer(db: Session, age=25):
    customer = model_setup.Customer(
        name=f"Test Customer {datetime.now().timestamp()}",
        age=age,
        monthly_income=2000,
        existing_loan_amount=0,
        address="Test Address"
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer

def create_test_account(db: Session, customer_id: int, balance=1000, account_type="savings"):
    account = model_setup.Account(
        customer_id=customer_id,
        balance=balance,
        account_type=account_type,
        withdrawal_count=0
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return account

def test_successful_transfer(db: Session):
    customer = create_test_customer(db)
    acc1 = create_test_account(db, customer.id, balance=1000)
    acc2 = create_test_account(db, customer.id, balance=500)

    result = transfer_service.create_transfer(db, acc1.id, acc2.id, 300)
    
    assert result["from_transaction"].direction == "DEBIT"
    assert result["to_transaction"].direction == "CREDIT"
    
    updated_acc1 = db.query(model_setup.Account).get(acc1.id)
    updated_acc2 = db.query(model_setup.Account).get(acc2.id)
    
    assert updated_acc1.balance == 700
    assert updated_acc2.balance == 800

def test_transfer_to_same_account_raises(db: Session):
    customer = create_test_customer(db)
    acc = create_test_account(db, customer.id)
    
    with pytest.raises(ValueError) as exc:
        transfer_service.create_transfer(db, acc.id, acc.id, 100)
    assert "Cannot transfer to the same account" in str(exc.value)

def test_transfer_from_fixed_account_raises(db: Session):
    customer = create_test_customer(db)
    acc_fixed = create_test_account(db, customer.id, account_type="fixed")
    acc2 = create_test_account(db, customer.id)
    
    with pytest.raises(ValueError) as exc:
        transfer_service.create_transfer(db, acc_fixed.id, acc2.id, 100)
    assert "Cannot transfer from a fixed deposit account" in str(exc.value)

def test_insufficient_balance_raises(db: Session):
    customer = create_test_customer(db)
    acc1 = create_test_account(db, customer.id, balance=50)
    acc2 = create_test_account(db, customer.id, balance=500)
    
    with pytest.raises(ValueError) as exc:
        transfer_service.create_transfer(db, acc1.id, acc2.id, 100)
    assert "Insufficient balance" in str(exc.value)

def test_get_transactions_returns_all(db: Session):
    customer = create_test_customer(db)
    acc1 = create_test_account(db, customer.id)
    acc2 = create_test_account(db, customer.id)
    
    transfer_service.create_transfer(db, acc1.id, acc2.id, 100)
    transfer_service.create_transfer(db, acc1.id, acc2.id, 50)
    
    transactions = transfer_service.get_transactions(db, acc1.id)
    assert len(transactions) == 2
    assert all(t.account_id == acc1.id for t in transactions)
