import os
import tempfile
import pytest
from app import app as flask_app
from database.db import init_db

@pytest.fixture
def app():
    """Create and configure a new app instance for each test."""
    # Create a temporary file to isolate the database for each test
    db_fd, db_path = tempfile.mkstemp()

    # Override database location in app configuration / modules
    import database.db
    original_db = database.db.DATABASE
    database.db.DATABASE = db_path

    flask_app.config.update({
        "TESTING": True,
        "SECRET_KEY": "test-secret-key",
    })

    # Initialize the test database
    with flask_app.app_context():
        init_db()

    yield flask_app

    # Cleanup
    os.close(db_fd)
    os.unlink(db_path)
    database.db.DATABASE = original_db

@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()

@pytest.fixture
def runner(app):
    """A test runner for the app's CLI commands."""
    return app.test_cli_runner()
