from sqlalchemy.orm import Session
from app.setups import model_setup
from datetime import datetime
from sqlalchemy import desc
from app.miscellaneous.logger_setup import setup_logger
logger = setup_logger(__name__, log_file=r'logs\bank_app.log')

def create_deposit(db: Session, 
                   account_id: int, 
                   amount: float) -> model_setup.Transactions:
    """
    Deposit a specified amount into an account.
    Args:
        db (Session): SQLAlchemy database session.
        account_id (int): ID of the account to deposit into.
        amount (float): Amount to deposit.
    Returns:
        Transactions: The created deposit transaction record.
    Raises:
        ValueError: If the account does not exist or is a fixed deposit account.
    """
    # Fetch account from database
    try:
        account = db.query(model_setup.Account).filter(model_setup.Account.id == account_id).first()

        if not account:
            logger.error("Deposit failed: Account ID %s not found", account_id)
            raise ValueError("Account not found")
        elif account.account_type.lower().startswith('fixed'):
            logger.error(
                "Deposit failed: Fixed deposit account ID %s cannot accept deposits", account_id
            )
            raise ValueError("This is a fixed deposit account. Please choose a current or savings account.")

        # Update account balance
        account.balance += amount
        # Create transaction record
        deposit = model_setup.Transactions(
            account_id=account_id,
            transaction_type='DEPOSIT',
            amount=amount,
            timestamp=datetime.now(),
            direction='CREDIT'
        )
        db.add(deposit)
        db.commit()
        db.refresh(deposit)
        logger.info(
                "Deposit successful | account_id=%s, amount=%s, new_balance=%s",
                account_id, amount, account.balance
            )
        return deposit

    except Exception as e:
        logger.exception("Unexpected error during deposit for account ID %s: %s", account_id, str(e))
        raise

def create_withdraw(db: Session, 
                    account_id: int, 
                    amount: float) -> model_setup.Transactions:
    """
    Withdraw a specified amount from an account.
    Args:
        db (Session): SQLAlchemy database session.
        account_id (int): ID of the account to withdraw from.
        amount (float): Amount to withdraw.
    Returns:
        Transactions: The created withdrawal transaction record.
    Raises:
        ValueError: If the account does not exist, is a fixed deposit account,
                    or if withdrawal limits are exceeded.
    """
    # Fetch account from database
    try:
        account = db.query(model_setup.Account).filter(model_setup.Account.id == account_id).first()
        if not account:
            logger.error("Withdrawal failed: Account ID %s not found", account_id)
            raise ValueError("Account not found")
        elif account.account_type.lower().startswith('fixed'):
            logger.error("Withdrawal failed: Fixed deposit account ID %s cannot withdraw", account_id)
            raise ValueError(
                "This is a fixed deposit account. Please choose a current or savings account."
            )
        elif account.balance < amount:
            logger.error("Withdrawal failed: Insufficient balance for account ID %s", account_id)
            raise ValueError("Insufficient balance!")
        elif account.account_type.lower().startswith('savings'):
            # Get the latest withdrawal transaction
            latest_withdraw = db.query(model_setup.Transactions)\
                                .filter(
                                    model_setup.Transactions.account_id == account_id,
                                    model_setup.Transactions.transaction_type == 'WITHDRAW'
                                )\
                                .order_by(desc(model_setup.Transactions.timestamp))\
                                .first()
            today = datetime.now().date()
            if latest_withdraw:
                last_withdraw_date = latest_withdraw.timestamp.date()
                if last_withdraw_date < today:
                    # It's a new day, reset the withdrawal count
                    account.withdrawal_count = 0
            if account.withdrawal_count >= 5:
                logger.warning("Withdrawal limit exceeded for account ID %s", account_id)
                raise ValueError("Withdrawal limit exceeded for today. Please try again tomorrow.")
        # Update account balance and withdrawal count
        account.balance -= amount
        account.withdrawal_count += 1
        # Create transaction record
        withdraw = model_setup.Transactions(
            account_id=account_id,
            transaction_type='WITHDRAW',
            amount=amount,
            timestamp=datetime.now(),
            direction='DEBIT'
        )
        db.add(withdraw)
        db.commit()
        db.refresh(withdraw)
        logger.info( "Withdrawal successful | account_id=%s, amount=%s, new_balance=%s, daily_withdraw_count=%s",
            account_id, amount, account.balance, account.withdrawal_count )
        return withdraw
    except Exception as e:
        logger.exception("Unexpected error during withdrawal for account ID %s: %s", account_id, str(e))
        raise