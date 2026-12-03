from app.models import Lead


def test_create_lead_phone_ok(client, db_session):
    r = client.post(
        "/api/leads",
        json={
            "name": "Иван",
            "contact_type": "phone",
            "phone": "+7 999 000-11-22",
            "service": "Стрижка",
        },
    )
    assert r.status_code == 200
    lead = db_session.query(Lead).first()
    assert lead is not None
    assert lead.phone == "+7 999 000-11-22"
    assert lead.email is None


def test_create_lead_email_ok(client, db_session):
    r = client.post(
        "/api/leads",
        json={
            "name": "Пётр",
            "contact_type": "email",
            "email": "petr@example.com",
            "service": "Маникюр",
        },
    )
    assert r.status_code == 200
    lead = db_session.query(Lead).first()
    assert lead.email == "petr@example.com"
    assert lead.phone is None


def test_create_lead_validation_errors(client):
    cases = [
        {"name": "", "contact_type": "phone", "phone": "+79990001122", "service": "X"},
        {"name": "Иван123", "contact_type": "phone", "phone": "+79990001122", "service": "X"},
        {"name": "Иван", "contact_type": "phone", "phone": "abc", "service": "X"},
        {"name": "Иван", "contact_type": "phone", "phone": "123", "service": "X"},
        {"name": "Иван", "contact_type": "email", "email": "not-an-email", "service": "X"},
        {"name": "Иван", "contact_type": "email", "service": "X"},
        {"name": "Иван", "contact_type": "phone", "service": "X"},
    ]
    for payload in cases:
        r = client.post("/api/leads", json=payload)
        assert r.status_code == 422, f"payload={payload} status={r.status_code}"


def test_admin_requires_auth(client):
    r = client.get("/admin", follow_redirects=False)
    assert r.status_code == 303
    assert r.headers["location"] == "/login"


def test_login_and_update_status(client, db_session):
    client.post(
        "/api/leads",
        json={
            "name": "Пётр",
            "contact_type": "phone",
            "phone": "+79990003344",
            "service": "Маникюр",
        },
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


def test_rate_limit_on_leads(client):
    statuses = []
    for i in range(12):
        r = client.post(
            "/api/leads",
            json={
                "name": "Иван",
                "contact_type": "phone",
                "phone": "+79990001122",
                "service": "Стрижка",
            },
        )
        statuses.append(r.status_code)
    assert statuses[0] == 200
    assert 429 in statuses
