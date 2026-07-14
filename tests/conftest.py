import pytest
from fastapi.testclient import TestClient

import storage
from main import app


@pytest.fixture
def client():
    """Return a TestClient with a clean in-memory store for every test."""
    storage.clear_all()
    return TestClient(app)


@pytest.fixture
def registered_client(client):
    """TestClient with two pre-registered users (alice, bob) ready to use."""
    client.post("/register", json={
        "user_id": "alice", "name": "Alice Smith",
        "email": "alice@example.com", "age": 25
    })
    client.post("/register", json={
        "user_id": "bob", "name": "Bob Jones",
        "email": "bob@example.com", "age": 30
    })
    return client
