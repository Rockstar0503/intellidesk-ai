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


def test_employee_cannot_resolve_or_see_other_tickets():
    owner, other = login(), login()
    body = {"title": "Printer", "description": "Printer is not printing"}
    ticket_id = client.post("/tickets", json=body, headers=owner).json()["id"]
    url = f"/tickets/{ticket_id}"
    assert client.patch(f"{url}/status", json={"status": "Resolved"}, headers=owner).status_code == 403
    assert client.post(f"{url}/comments", json={"text": "hi"}, headers=other).status_code == 404
    reply = client.post(f"{url}/comments", json={"text": "Any update?"}, headers=owner)
    assert reply.json()["comments"][0]["author_name"] == "Test"


def test_only_engineer_gets_suggestion(monkeypatch):
    from sqlalchemy import select

    from app import ai
    from app.core.database import SessionLocal
    from app.models import User

    monkeypatch.setattr(ai, "ask_groq", lambda *args: {
        "category": "Network", "priority": "High", "team": "Network", "steps": ["Restart VPN"]})
    employee, engineer = login(), login()
    with SessionLocal() as db:
        db.scalars(select(User).order_by(User.id.desc())).first().role = "engineer"
        db.commit()
    body = {"title": "VPN down", "description": "VPN is not connecting"}
    ticket_id = client.post("/tickets", json=body, headers=employee).json()["id"]
    url = f"/tickets/{ticket_id}/suggestion"
    assert client.post(url, headers=employee).status_code == 403
    assert client.post(url, headers=engineer).json()["source"] == "VPN not connecting"


def test_role_chosen_at_registration(monkeypatch):
    monkeypatch.setenv("ENGINEER_CODE", "test-code")
    user = {"name": "Rahul", "email": f"{uuid.uuid4().hex}@example.com",
            "password": "secret123", "role": "engineer"}
    assert client.post("/auth/register", json=user).status_code == 403
    user["staff_code"] = "test-code"
    assert client.post("/auth/register", json=user).status_code == 201
    assert client.post("/auth/login", json=user).json()["role"] == "engineer"
    assert client.post("/auth/register", json={**user, "role": "admin"}).status_code == 422


def test_engineer_assigns_ticket(monkeypatch):
    monkeypatch.setenv("ENGINEER_CODE", "test-code")
    engineer = {"name": "Asha", "email": f"{uuid.uuid4().hex}@example.com", "password": "secret123",
                "role": "engineer", "staff_code": "test-code"}
    client.post("/auth/register", json=engineer)
    token = client.post("/auth/login", json=engineer).json()["token"]
    staff, employee = {"Authorization": f"Bearer {token}"}, login()
    body = {"title": "Email", "description": "Email is not sending"}
    ticket_id = client.post("/tickets", json=body, headers=employee).json()["id"]
    me = [e for e in client.get("/tickets/engineers", headers=staff).json() if e["name"] == "Asha"][-1]
    url = f"/tickets/{ticket_id}/assignment"
    change = {"engineer_id": me["id"], "priority": "High"}
    assert client.patch(url, json=change, headers=employee).status_code == 403
    result = client.patch(url, json=change, headers=staff).json()
    assert (result["assignee_name"], result["priority"]) == ("Asha", "High")


def test_only_admin_changes_roles():
    from sqlalchemy import select

    from app.core.database import SessionLocal
    from app.models import User

    admin, employee = login(), login()
    assert client.get("/users", headers=employee).status_code == 403
    with SessionLocal() as db:
        first, second = db.scalars(select(User).order_by(User.id.desc()).limit(2)).all()
        second.role = "admin"
        target = first.id
        db.commit()
    reply = client.patch(f"/users/{target}/role", json={"role": "engineer"}, headers=admin)
    assert reply.json()["role"] == "engineer"


def test_only_admin_adds_articles():
    from sqlalchemy import select

    from app.core.database import SessionLocal
    from app.models import User

    admin = login()
    with SessionLocal() as db:
        db.scalars(select(User).order_by(User.id.desc())).first().role = "admin"
        db.commit()
    article = {"title": "Monitor blank", "content": "Check the power cable."}
    assert client.post("/articles", json=article, headers=login()).status_code == 403
    assert client.post("/articles", json=article, headers=admin).status_code == 201


def test_employee_cannot_see_dashboard():
    assert client.get("/stats", headers=login()).status_code == 403


def test_history_and_private_notes():
    employee = login()
    body = {"title": "Laptop", "description": "Laptop will not start"}
    ticket_id = client.post("/tickets", json=body, headers=employee).json()["id"]
    history = client.get(f"/tickets/{ticket_id}/history", headers=employee).json()
    assert history[0]["text"] == "Created the ticket"
    assert client.get(f"/tickets/{ticket_id}/notes", headers=employee).status_code == 403


def test_requester_is_notified():
    from sqlalchemy import select

    from app.core.database import SessionLocal
    from app.models import User

    employee, engineer = login(), login()
    with SessionLocal() as db:
        db.scalars(select(User).order_by(User.id.desc())).first().role = "engineer"
        db.commit()
    body = {"title": "Keyboard", "description": "Keyboard is not typing"}
    ticket_id = client.post("/tickets", json=body, headers=employee).json()["id"]
    client.patch(f"/tickets/{ticket_id}/status", json={"status": "In Progress"}, headers=engineer)
    assert "In Progress" in client.get("/notifications", headers=employee).json()[0]["text"]
    assert client.get("/notifications", headers=engineer).json() == []
    client.post("/notifications/read", headers=employee)
    assert client.get("/notifications", headers=employee).json()[0]["is_read"]


def test_upload_checks_type_and_owner():
    owner, other = login(), login()
    body = {"title": "Screen", "description": "Screen shows an error"}
    ticket_id = client.post("/tickets", json=body, headers=owner).json()["id"]
    url = f"/tickets/{ticket_id}/attachments"
    bad = {"file": ("a.png", b"not really a picture", "image/png")}
    good = {"file": ("a.png", b"\x89PNG data", "image/png")}
    assert client.post(url, files=bad, headers=owner).status_code == 415
    assert client.post(url, files=good, headers=owner).status_code == 201
    assert client.get(url, headers=other).status_code == 404


def test_reset_password_and_logout(caplog):
    import logging

    email = f"{uuid.uuid4().hex}@example.com"
    user = {"name": "Meena", "email": email, "password": "secret123"}
    client.post("/auth/register", json=user)
    token = client.post("/auth/login", json=user).json()["token"]
    headers = {"Authorization": f"Bearer {token}"}
    assert client.post("/auth/logout", headers=headers).status_code == 204
    assert client.get("/tickets", headers=headers).status_code == 401
    with caplog.at_level(logging.INFO, logger="uvicorn.error"):
        client.post("/auth/forgot", json={"email": email})
    code = caplog.messages[-1].split()[-1]
    new = {"code": code, "password": "newpass123"}
    assert client.post("/auth/reset", json=new).status_code == 200
    assert client.post("/auth/reset", json=new).status_code == 400
    assert client.post("/auth/login", json={**user, "password": "newpass123"}).status_code == 200


def test_unknown_email_cannot_reset():
    reply = client.post("/auth/forgot", json={"email": "nobody@example.com"})
    assert reply.status_code == 404


def test_admin_manages_categories():
    from sqlalchemy import select

    from app.core.database import SessionLocal
    from app.models import User

    admin = login()
    with SessionLocal() as db:
        db.scalars(select(User).order_by(User.id.desc())).first().role = "admin"
        db.commit()
    employee, item = login(), {"name": "Network"}
    assert client.post("/lookups/categories", json=item, headers=employee).status_code == 403
    category = client.post("/lookups/categories", json=item, headers=admin).json()
    body = {"title": "Wifi", "description": "Wifi keeps dropping", "category_id": category["id"]}
    assert client.post("/tickets", json=body, headers=employee).json()["category"] == "Network"


def test_team_lead_and_membership():
    from sqlalchemy import select

    from app.core.database import SessionLocal
    from app.models import User

    admin = login()
    with SessionLocal() as db:
        db.scalars(select(User).order_by(User.id.desc())).first().role = "admin"
        db.commit()
    person = login()
    team = client.post("/lookups/teams", json={"name": "Desk"}, headers=admin).json()
    me = max(client.get("/users", headers=admin).json(), key=lambda u: u["id"])
    url = f"/users/{me['id']}"
    assert client.patch(f"{url}/role", json={"role": "team_lead"}, headers=admin).status_code == 200
    reply = client.patch(f"{url}/membership", json={"team_id": team["id"]}, headers=admin)
    assert reply.json()["team_id"] == team["id"]
    assert client.get("/tickets/engineers", headers=person).status_code == 200


def test_search_by_meaning_and_fallback(monkeypatch):
    from types import SimpleNamespace

    from app import ai

    articles = [SimpleNamespace(title="VPN", content="remote access"),
                SimpleNamespace(title="Printer", content="paper and toner")]
    monkeypatch.setattr(ai, "embed", lambda texts: [[1, 0], [0.9, 0.1], [0, 1]])
    assert ai.find_article("cannot connect from home", articles)[0] == "VPN"

    def broken(texts):
        raise RuntimeError("model unavailable")

    monkeypatch.setattr(ai, "embed", broken)
    assert ai.find_article("printer has no paper", articles)[0] == "Printer"
