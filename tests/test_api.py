from app.models import Lead


def test_create_lead_ok(client, db_session):
    r = client.post(
        "/api/leads",
        json={"name": "Иван", "phone": "79990001122", "service": "Стрижка"},
    )
    assert r.status_code == 200
    assert r.json()["ok"] is True
    lead = db_session.query(Lead).first()
    assert lead is not None
    assert lead.status == "new"


def test_create_lead_validation_error(client):
    r = client.post(
        "/api/leads",
        json={"name": "", "phone": "1", "service": "X"},
    )
    assert r.status_code == 422


def test_admin_requires_auth(client):
    r = client.get("/admin", follow_redirects=False)
    assert r.status_code == 303
    assert r.headers["location"] == "/login"


def test_login_and_update_status(client, db_session):
    client.post(
        "/api/leads",
        json={"name": "Пётр", "phone": "79990003344", "service": "Маникюр"},
    )
    lead = db_session.query(Lead).first()

    r = client.post(
        "/auth/login",
        data={"username": "admin", "password": "admin"},
        follow_redirects=False,
    )
    assert r.status_code == 303

    r = client.get("/admin")
    assert r.status_code == 200

    r = client.post(
        f"/admin/{lead.id}/status",
        data={"status": "done"},
        follow_redirects=False,
    )
    assert r.status_code == 303

    db_session.expire_all()
    updated = db_session.query(Lead).filter(Lead.id == lead.id).first()
    assert updated.status == "done"


def test_wrong_password(client):
    r = client.post(
        "/auth/login",
        data={"username": "admin", "password": "wrong"},
        follow_redirects=False,
    )
    assert r.status_code == 303
    assert "error=1" in r.headers["location"]
