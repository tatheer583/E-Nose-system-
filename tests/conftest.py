import pytest

from app import create_app
from models import db
from telemetry import CHANNELS


@pytest.fixture(scope="module")
def app():
    return create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "DATASET": None,
            "WRITE_KEY": None,
        }
    )


@pytest.fixture
def client(app):
    with app.app_context():
        db.drop_all()
        db.create_all()
    return app.test_client()


@pytest.fixture
def frame():
    return dict.fromkeys(CHANNELS, 20)
