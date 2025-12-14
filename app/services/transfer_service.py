from sqlalchemy.orm import Session
from app.setups import model_setup
from datetime import datetime
from typing import Dict
from app.miscellaneous.logger_setup import setup_logger
logger = setup_logger(__name__, log_file=r'logs\bank_app.log')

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
    try:
        # Fetch accounts
        from_account = db.query(model_setup.Account).filter(
            model_setup.Account.id == from_account_id
        ).first()
        to_account = db.query(model_setup.Account).filter(
            model_setup.Account.id == to_account_id
        ).first()
        # Validation checks
        if from_account_id == to_account_id:
            logger.error("Transfer failed: Same source and destination account | account_id=%s", from_account_id)
            raise ValueError("Cannot transfer to the same account")
        if not from_account or not to_account:
            logger.error("Transfer failed: Account not found | from_account=%s, to_account=%s", from_account_id, to_account_id)
            raise ValueError("Account not found")
        if from_account.account_type.lower() == "fixed":
            logger.error("Transfer failed: Source account is fixed deposit | from_account=%s", from_account_id)
            raise ValueError("Cannot transfer from a fixed deposit account.")
        if to_account.account_type.lower() == "fixed":
            logger.error("Transfer failed: Destination account is fixed deposit | to_account=%s", to_account_id)
            raise ValueError("Cannot transfer to a fixed deposit account.")
        if from_account.balance < amount:
            logger.error("Transfer failed: Insufficient balance | from_account=%s, amount=%s", from_account_id, amount)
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
        logger.info( "Transfer successful | from_account=%s, to_account=%s, amount=%s",
            from_account_id, to_account_id, amount )
        return {
            "from_transaction": transfer_from,
            "to_transaction": transfer_to
        }
    except Exception as e:
        logger.exception( "Unexpected error during transfer | from_account=%s, to_account=%s, amount=%s: %s",
            from_account_id, to_account_id, amount, str(e) )
        raise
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
    try:
        account = db.query(model_setup.Account).filter(model_setup.Account.id == account_id).first()
        if not account:
            logger.error("Get transactions failed: Account not found | account_id=%s", account_id)
            raise ValueError("Account not found")
        transactions = db.query(model_setup.Transactions).filter(
            model_setup.Transactions.account_id == account_id
        ).all()
        logger.info("Fetched %s transactions for account_id=%s", len(transactions), account_id)
        return transactions
    except Exception as e:
        logger.exception("Unexpected error fetching transactions for account_id=%s: %s", account_id, str(e))
        raise