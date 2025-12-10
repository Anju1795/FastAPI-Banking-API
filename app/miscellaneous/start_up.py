"""
Application initialization utilities.
This module is intended to run startup initialization tasks,
such as creating a default test user when the application starts.
"""
from app.setups.db_setup import create_test_user

def init_app() -> None:
    """
    Initialize the application by executing required startup tasks.
    Currently performs:
        - create_test_user(): Ensures a default user exists for development/testing.
    Returns:
        None
    """
    # Create a default user if not already present.
    create_test_user()
