from sqlalchemy.orm import Session
from app.setups import model_setup
from datetime import datetime
from typing import Dict

def create_transfer(
    db: Session,
    from_account_id: int,
    to_account_id: int,
    amount: float
) -> Dict[str, model_setup.Transactions]:
    """
    Transfer funds from one account to another, creating corresponding transaction records.
    Args:
        db (Session): SQLAlchemy database session.
        from_account_id (int): ID of the account to debit.
        to_account_id (int): ID of the account to credit.
        amount (float): Amount to transfer.
    Returns:
        Dict[str, Transactions]: Dictionary with 'from_transaction' and 'to_transaction' objects.
    Raises:
        ValueError: If accounts are invalid, identical, from_account is a fixed account, or insufficient balance.
    """
    # Fetch accounts
    from_account = db.query(model_setup.Account).filter(
        model_setup.Account.id == from_account_id
    ).first()
    to_account = db.query(model_setup.Account).filter(
        model_setup.Account.id == to_account_id
    ).first()

    # Validation checks
    if from_account_id == to_account_id:
        raise ValueError("Cannot transfer to the same account")
    if not from_account or not to_account:
        raise ValueError("Account not found")
    if from_account.account_type.lower() == "fixed":
        raise ValueError("Cannot transfer from a fixed deposit account.")
    if to_account.account_type.lower() == "fixed":
        raise ValueError("Cannot transfer to a fixed deposit account.")
    if from_account.balance < amount:
        raise ValueError("Insufficient balance.")

    # Update balances
    from_account.balance -= amount
    to_account.balance += amount

    # Create transaction records
    timestamp = datetime.now()
    transfer_from = model_setup.Transactions(
        account_id=from_account.id,
        transaction_type='TRANSFER',
        amount=amount,
        timestamp=timestamp,
        direction='DEBIT'
    )
    transfer_to = model_setup.Transactions(
        account_id=to_account.id,
        transaction_type='TRANSFER',
        amount=amount,
        timestamp=timestamp,
        direction='CREDIT'
    )

    db.add_all([transfer_from, transfer_to])
    db.commit()
    db.refresh(transfer_from)
    db.refresh(transfer_to)

    return {
        "from_transaction": transfer_from,
        "to_transaction": transfer_to
    }

def get_transactions(db: Session, account_id: int) -> list[model_setup.Transactions]:
    """
    Fetch all transactions for a specific account.
    Args:
        db (Session): SQLAlchemy database session.
        account_id (int): ID of the account.
    Returns:
        List[Transactions]: List of transactions for the account.
    Raises:
        ValueError: If account does not exist.
    """
    account = db.query(model_setup.Account).filter(model_setup.Account.id == account_id).first()
    if not account:
        raise ValueError("Account not found")

    return db.query(model_setup.Transactions).filter(
        model_setup.Transactions.account_id == account_id
    ).all()