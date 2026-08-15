import pytest
from app import create_app
from config import TestingConfig
from backend.models import db

@pytest.fixture
def app():
    """Create and configure a clean Flask app instance for testing."""
    app = create_app(TestingConfig)
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    """A test client for sending HTTP requests to the app."""
    return app.test_client()

@pytest.fixture
def runner(app):
    """A test CLI runner for app commands."""
    return app.test_cli_runner()
