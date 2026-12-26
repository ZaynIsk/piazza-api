import os

# Set a test-only secret before importing application/security.
os.environ["JWT_SECRET"] = "test-only-secret-not-for-deployment-123456789"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from datetime import datetime, timezone, timedelta
import pytest
import routers.posts
import routers.topics
from sqlalchemy.orm import sessionmaker

from application import create_app
from database import get_db


@pytest.fixture
def client(tmp_path):
    # Each test gets a fresh SQLite database.
    engine = create_engine(
        f"sqlite:///{tmp_path / 'auth-test.db'}",
        connect_args={"check_same_thread": False},
    )
    sessions = sessionmaker(bind=engine)
    app = create_app(engine)

    def override_db():
        with sessions() as session:
            yield session
            
    app.dependency_overrides[get_db] = override_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


class TestClock():
    def __init__(self):
        self.current = datetime(2024, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
    def now(self):
        return self.current
    def advance(self,**kwargs):
        self.current += timedelta(**kwargs)

@pytest.fixture
def clock(monkeypatch):
    fake = TestClock()
    monkeypatch.setattr(routers.posts, "utc_now", fake.now)
    monkeypatch.setattr(routers.topics, "utc_now", fake.now)
    return fake
