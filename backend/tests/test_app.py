import os
import uuid

os.environ["DATABASE_URL"] = "sqlite:///./test.db"

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

client = TestClient(app)


def login():
    user = {"name": "Test", "email": f"{uuid.uuid4().hex}@example.com", "password": "secret123"}
    assert client.post("/auth/register", json=user).status_code == 201
    token = client.post("/auth/login", json=user).json()["token"]
    return {"Authorization": f"Bearer {token}"}


def test_employee_sees_only_own_tickets():
    first, second = login(), login()
    body = {"title": "VPN down", "description": "Cannot connect from home"}
    assert client.post("/tickets", json=body, headers=first).status_code == 201
    assert len(client.get("/tickets", headers=first).json()) == 1
    assert client.get("/tickets", headers=second).json() == []


def test_tickets_need_login():
    assert client.get("/tickets").status_code in (401, 403)
