from __future__ import annotations

from io import BytesIO

import pytest
from flask.testing import FlaskClient

from participium import create_app
from participium.core.security import hash_password
from participium.database import close_connection, get_session
from participium.models.category import Category
from participium.models.enums import Role

from participium.models.user import User


@pytest.fixture
def app(monkeypatch, tmp_path):
    monkeypatch.setenv("DATABASE_URL", "sqlite+pysqlite:///:memory:")
    monkeypatch.setenv("AUTO_INIT_DB", "true")
    monkeypatch.setenv("BOOTSTRAP_REFERENCE_DATA", "false")
    monkeypatch.setenv("BOOTSTRAP_DEMO_DATA", "false")
    monkeypatch.setenv("MEDIA_ROOT", str(tmp_path / "uploads"))
    monkeypatch.setenv("MAIL_OUTBOX_DIR", str(tmp_path / "outbox"))

    application = create_app()
    application.config.update(TESTING=True)
    yield application
    close_connection()


@pytest.fixture
def client(app) -> FlaskClient:
    return app.test_client()


def _seed_user(app, *, username, email, password="pass123", role=Role.CITIZEN,
               is_email_verified=True, is_active=True, category_id=None):
    with app.app_context():
        session = get_session()
        user = User(
            username=username,
            first_name="Test",
            last_name="User",
            email=email,
            password_hash=hash_password(password),
            role=role,
            is_active=is_active,
            is_email_verified=is_email_verified,
            email_notifications_enabled=True,
            category_id=category_id,
        )
        session.add(user)
        session.commit()
        return user.id


def _seed_category(app, name="Roads", *, is_active=True):
    with app.app_context():
        session = get_session()
        category = Category(name=name, is_active=is_active)
        session.add(category)
        session.commit()
        return category.id


def _login(client, identifier, password="pass123"):
    return client.post(
        "/api/v1/auth/login",
        json={"identifier": identifier, "password": password},
    )



@pytest.mark.e2e
class TestPublicEndpoints:
    def test_health_check(self, client):
        response = client.get("/api/v1/health")

        assert response.status_code == 200
        assert response.get_json() == {"status": "ok"}

    def test_reference_data(self, client):
        response = client.get("/api/v1/meta/reference-data")

        assert response.status_code == 200
        data = response.get_json()
        assert "roles" in data
        assert "report_statuses" in data
        assert "public_report_statuses" in data

    def test_list_categories_empty(self, client):
        response = client.get("/api/v1/categories")

        assert response.status_code == 200
        assert response.get_json() == []

    def test_list_categories_with_data(self, client, app):
        _seed_category(app, "Waste")

        response = client.get("/api/v1/categories")

        assert response.status_code == 200
        names = [c["name"] for c in response.get_json()]
        assert "Waste" in names

    def test_list_reports_empty(self, client):
        response = client.get("/api/v1/reports")

        assert response.status_code == 200
        assert response.get_json() == []

    def test_list_reports_with_filters(self, client):
        response = client.get("/api/v1/reports?sort=asc&status=Resolved")

        assert response.status_code == 200

    def test_export_reports_empty(self, client):
        response = client.get("/api/v1/reports/export")

        assert response.status_code == 200
        assert response.content_type.startswith("text/csv")

    def test_public_stats(self, client):
        response = client.get("/api/v1/stats/public")

        assert response.status_code == 200
        data = response.get_json()
        assert "by_category" in data or isinstance(data, dict)

    def test_unknown_route_returns_404(self, client):
        response = client.get("/api/v1/does-not-exist")

        assert response.status_code == 404
        assert "error" in response.get_json()



@pytest.mark.e2e
class TestAuthFlow:
    def test_register_creates_user(self, client):
        response = client.post("/api/v1/auth/register", json={
            "username": "citizen1",
            "first_name": "Ci",
            "last_name": "Tizen",
            "email": "citizen1@example.com",
            "password": "pass123",
        })

        assert response.status_code == 201
        data = response.get_json()
        assert data["user"]["username"] == "citizen1"

    def test_register_missing_fields_returns_400(self, client):
        response = client.post("/api/v1/auth/register", json={"username": "x"})

        assert response.status_code == 400

    def test_register_and_verify_email(self, client):
        reg = client.post("/api/v1/auth/register", json={
            "username": "verify_me",
            "first_name": "V",
            "last_name": "M",
            "email": "verifyme@example.com",
            "password": "pass123",
        })
        assert reg.status_code == 201
        verification_url = reg.get_json().get("verification_url")
        assert verification_url is not None

        token = verification_url.rsplit("/", 1)[-1]
        verify_response = client.get(f"/api/v1/auth/verify/{token}")

        assert verify_response.status_code == 200
        assert "verified" in verify_response.get_json().get("message", "").lower()

    def test_verify_invalid_token_returns_400(self, client):
        response = client.get("/api/v1/auth/verify/not-a-real-token")

        assert response.status_code == 400

    def test_login_success(self, app, client):
        _seed_user(app, username="loginuser", email="loginuser@example.com")

        response = _login(client, "loginuser")

        assert response.status_code == 200
        data = response.get_json()
        assert data["user"]["username"] == "loginuser"

    def test_login_wrong_password_returns_401(self, app, client):
        _seed_user(app, username="wrongpw", email="wrongpw@example.com")

        response = _login(client, "wrongpw", password="WRONGPASSWORD")

        assert response.status_code == 401

    def test_logout(self, app, client):
        _seed_user(app, username="logoutme", email="logoutme@example.com")
        _login(client, "logoutme")

        response = client.post("/api/v1/auth/logout")

        assert response.status_code == 200

    def test_protected_route_without_login_returns_401(self, client):
        response = client.get("/api/v1/users/me")

        assert response.status_code == 401

