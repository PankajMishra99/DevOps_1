import pytest
from fastapi.testclient import TestClient

from backend.app.main import create_app


@pytest.fixture
def client():
    application = create_app("sqlite://")
    with TestClient(application) as test_client:
        yield test_client
