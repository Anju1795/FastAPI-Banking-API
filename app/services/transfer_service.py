from sqlalchemy.orm import Session

from app.setups import model_setup

from datetime import datetime

 

def create_transfer(db: Session, from_account_id: int, to_account_id: int, amount: float):

    from_account = db.query(model_setup.Account).filter(model_setup.Account.id == from_account_id).first()

    to_account = db.query(model_setup.Account).filter(model_setup.Account.id == to_account_id).first()

 

    if not from_account or not to_account:

        raise ValueError("Account not found")

    if from_account.balance < amount:

        raise ValueError("Insufficient balance")

 

    from_account.balance -= amount

    to_account.balance += amount

 

    transfer = model_setup.Transfer(

        from_account_id=from_account_id,

        to_account_id=to_account_id,

        amount=amount,

        timestamp=datetime.now()

    )

 

    db.add(transfer)

    db.commit()

    db.refresh(transfer)

    return transfer

 

def get_transfers(db: Session, account_id: int):

    return db.query(model_setup.Transfer).filter(

        (model_setup.Transfer.from_account_id == account_id) |

        (model_setup.Transfer.to_account_id == account_id)

    ).all()