"""End-to-end tests for the operator API surface.

Owner: Anisa Sula

Covers /api/v1/operator/... routes:
  - pending reports
  - assigned reports
  - assign report
  - update report status
  - role-based access control
"""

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


def _seed_user(
    app,
    *,
    username,
    email,
    password="pass123",
    role=Role.CITIZEN,
    is_email_verified=True,
    is_active=True,
    category_id=None,
):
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


def _fake_photo(filename="photo.jpg"):
    return (BytesIO(b"fake image data"), filename)


@pytest.mark.e2e
class TestOperatorEndpoints:
    def _setup_pending_report(self, app, client):
        category_id = _seed_category(app, "Roads and Urban Furniture")

        _seed_user(
            app,
            username="operator_anisa",
            email="operator_anisa@example.com",
            role=Role.OPERATOR,
            category_id=category_id,
        )

        _seed_user(
            app,
            username="citizen_reporter_anisa",
            email="citizen_reporter_anisa@example.com",
        )

        _login(client, "citizen_reporter_anisa")

        created = client.post(
            "/api/v1/reports",
            data={
                "title": "Damaged road sign",
                "description": "The road sign is damaged and needs repair.",
                "category_id": str(category_id),
                "latitude": "45.0703",
                "longitude": "7.6869",
                "photos": _fake_photo(),
            },
            content_type="multipart/form-data",
        )

        assert created.status_code == 201
        report_id = created.get_json()["id"]

        client.post("/api/v1/auth/logout")
        _login(client, "operator_anisa")

        return report_id

    def test_operator_list_pending_reports(self, app, client):
        report_id = self._setup_pending_report(app, client)

        response = client.get("/api/v1/operator/reports/pending")

        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert any(report["id"] == report_id for report in data)

    def test_operator_list_assigned_reports_empty_before_assignment(self, app, client):
        self._setup_pending_report(app, client)

        response = client.get("/api/v1/operator/reports/assigned")

        assert response.status_code == 200
        assert response.get_json() == []

    def test_operator_assign_report(self, app, client):
        report_id = self._setup_pending_report(app, client)

        response = client.post(f"/api/v1/operator/reports/{report_id}/assign")

        assert response.status_code == 200
        data = response.get_json()
        assert data["id"] == report_id
        assert data["status"] == "Assigned"

    def test_operator_list_assigned_reports_after_assignment(self, app, client):
        report_id = self._setup_pending_report(app, client)

        assign = client.post(f"/api/v1/operator/reports/{report_id}/assign")
        assert assign.status_code == 200

        response = client.get("/api/v1/operator/reports/assigned")

        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert any(report["id"] == report_id for report in data)

    def test_operator_update_report_status_to_in_progress(self, app, client):
        report_id = self._setup_pending_report(app, client)

        assign = client.post(f"/api/v1/operator/reports/{report_id}/assign")
        assert assign.status_code == 200

        response = client.post(
            f"/api/v1/operator/reports/{report_id}/status",
            json={
                "status": "In Progress",
                "note": "Operator started working on the issue.",
            },
        )

        assert response.status_code == 200
        data = response.get_json()
        assert data["id"] == report_id
        assert data["status"] == "In Progress"

    def test_operator_update_report_status_invalid_value_returns_400(self, app, client):
        report_id = self._setup_pending_report(app, client)

        assign = client.post(f"/api/v1/operator/reports/{report_id}/assign")
        assert assign.status_code == 200

        response = client.post(
            f"/api/v1/operator/reports/{report_id}/status",
            json={
                "status": "Invalid Status",
                "note": "Invalid status test.",
            },
        )

        assert response.status_code == 400
        assert "error" in response.get_json()

    def test_citizen_cannot_access_operator_pending_reports(self, app, client):
        _seed_user(app, username="normal_citizen", email="normal@example.com")
        _login(client, "normal_citizen")

        response = client.get("/api/v1/operator/reports/pending")

        assert response.status_code == 403

    def test_anonymous_user_cannot_access_operator_pending_reports(self, client):
        response = client.get("/api/v1/operator/reports/pending")

        assert response.status_code == 401