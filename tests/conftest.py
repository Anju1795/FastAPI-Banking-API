import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.setups.model_setup import Base

@pytest.fixture
def db():
    # Create in-memory database for each test
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Provide session to test
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
