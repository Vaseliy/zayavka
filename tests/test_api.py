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


def test_rate_limit_on_leads(client):
    """После N запросов в минуту — 429."""
    statuses = []
    for i in range(12):
        r = client.post(
            "/api/leads",
            json={"name": f"User{i}", "phone": "79990001122", "service": "Стрижка"},
        )
        statuses.append(r.status_code)
    assert 429 in statuses
    assert statuses.count(429) >= 1
    assert statuses[0] == 200


def test_security_headers(client):
    """Проверка security headers на главной."""
    r = client.get("/")
    assert r.headers["X-Content-Type-Options"] == "nosniff"
    assert r.headers["X-Frame-Options"] == "DENY"
    assert "Content-Security-Policy" in r.headers
