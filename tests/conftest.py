import pytest

from api.app import create_app
from api.models import Smoke


@pytest.fixture()
def app():
    app = create_app('config.TestingConfig')
    yield app
    Smoke.drop_collection()


@pytest.fixture()
def client(app):
    return app.test_client()
