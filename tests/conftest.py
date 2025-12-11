import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from app.setups.model_setup import Base


@pytest.fixture
def db() -> Session:
    """
    Pytest fixture that creates an isolated in-memory SQLite database 
    for each test function.
    This ensures:
    - Tests never affect the real database.
    - Each test starts with a clean database state.
    - Tables are created fresh for every test.
    - A SQLAlchemy session is provided and safely closed afterward.
    Yields:
        Session: A SQLAlchemy session bound to an in-memory SQLite database.
    """
    # Create an in-memory SQLite engine (fast, isolated, auto-discarded)
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False}
    )

    # Create a new session factory bound to this temporary engine
    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    # Create all tables defined in SQLAlchemy models
    Base.metadata.create_all(bind=engine)

    # Create a session for the test
    session: Session = TestingSessionLocal()

    try:
        # Provide the session to the test function
        yield session
    finally:
        # Ensure the session is always closed after the test
        session.close()