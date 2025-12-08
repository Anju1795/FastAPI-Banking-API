import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent.parent))
from sqlalchemy import text
from app.setups.db_setup import engine
from sqlalchemy.orm import sessionmaker

SessionLocal = sessionmaker(bind=engine)
session = SessionLocal()

# Delete all data from tables
session.execute(text("DELETE FROM transfers"))
session.execute(text("DELETE FROM accounts"))
session.execute(text("DELETE FROM customers"))

session.commit()
session.close()

print("All data cleared!")
