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


def _fake_photo(filename="photo.jpg"):
    return (BytesIO(b"fake image data"), filename)


@pytest.mark.e2e
class TestCitizenEndpoints:
    def _as_citizen(self, app, client, username="citizen_x", email=None):
        email = email or f"{username}@example.com"
        _seed_user(app, username=username, email=email)
        _login(client, username)
        return username

    def test_get_me(self, app, client):
        self._as_citizen(app, client)
        r = client.get("/api/v1/users/me")
        assert r.status_code == 200
        assert r.get_json()["username"] == "citizen_x"

    def test_update_me_json(self, app, client):
        self._as_citizen(app, client, username="updatable")
        r = client.put("/api/v1/users/me", json={"first_name": "Updated"})
        assert r.status_code == 200
        assert r.get_json()["first_name"] == "Updated"

    def test_update_me_form(self, app, client):
        self._as_citizen(app, client, username="formuser")
        r = client.put(
            "/api/v1/users/me",
            data={"last_name": "FormUpdated"},
            content_type="multipart/form-data",
        )
        assert r.status_code == 200

    def test_my_reports_empty(self, app, client):
        self._as_citizen(app, client, username="noreports")
        r = client.get("/api/v1/users/me/reports")
        assert r.status_code == 200
        assert r.get_json() == []

    def test_create_report(self, app, client):
        category_id = _seed_category(app, "Potholes")
        self._as_citizen(app, client, username="reporter")

        r = client.post(
            "/api/v1/reports",
            data={
                "title": "Big pothole",
                "description": "There is a big pothole on Main St",
                "category_id": str(category_id),
                "latitude": "40.7128",
                "longitude": "-74.0060",
                "photos": _fake_photo(),
            },
            content_type="multipart/form-data",
        )

        assert r.status_code == 201
        data = r.get_json()
        assert data["title"] == "Big pothole"
        return data["id"]

    def test_get_report_detail(self, app, client):
        category_id = _seed_category(app, "Graffiti")
        self._as_citizen(app, client, username="detailreporter")

        create = client.post(
            "/api/v1/reports",
            data={
                "title": "Graffiti wall",
                "description": "Graffiti on public wall",
                "category_id": str(category_id),
                "latitude": "41.0",
                "longitude": "-74.0",
                "photos": _fake_photo(),
            },
            content_type="multipart/form-data",
        )
        assert create.status_code == 201
        report_id = create.get_json()["id"]

        r = client.get(f"/api/v1/reports/{report_id}")
        assert r.status_code == 200
        assert r.get_json()["id"] == report_id

    def test_follow_and_unfollow_report(self, app, client):
        category_id = _seed_category(app, "Lighting")
        _seed_user(app, username="creator", email="creator@example.com")
        _seed_user(app, username="op_light", email="op_light@example.com",
                   role=Role.OPERATOR, category_id=category_id)
        _login(client, "creator")

        create = client.post(
            "/api/v1/reports",
            data={
                "title": "Broken light",
                "description": "Street light out",
                "category_id": str(category_id),
                "latitude": "40.0",
                "longitude": "-73.0",
                "photos": _fake_photo(),
            },
            content_type="multipart/form-data",
        )
        assert create.status_code == 201
        report_id = create.get_json()["id"]
        client.post("/api/v1/auth/logout")

        _login(client, "op_light")
        assert client.post(f"/api/v1/operator/reports/{report_id}/assign").status_code == 200
        client.post("/api/v1/auth/logout")

        _seed_user(app, username="follower", email="follower@example.com")
        _login(client, "follower")

        assert client.post(f"/api/v1/reports/{report_id}/follow").status_code == 200
        assert client.delete(f"/api/v1/reports/{report_id}/follow").status_code == 200

    def test_notifications_empty_by_default(self, app, client):
        self._as_citizen(app, client, username="notifless")
        r = client.get("/api/v1/users/me/notifications")
        assert r.status_code == 200
        assert r.get_json() == []

    def test_create_report_invalid_category(self, app, client):
        self._as_citizen(app, client, username="badcat")

        r = client.post(
            "/api/v1/reports",
            data={
                "title": "T",
                "description": "D",
                "category_id": "99999",
                "latitude": "1.0",
                "longitude": "1.0",
                "photos": _fake_photo(),
            },
            content_type="multipart/form-data",
        )
        assert r.status_code == 400

    def test_citizen_cannot_access_admin_route(self, app, client):
        self._as_citizen(app, client, username="notadmin")
        assert client.get("/api/v1/admin/users").status_code == 403

    def test_delete_account(self, app, client):
        _seed_user(app, username="todelete", email="todelete@example.com")
        _login(client, "todelete")

        r = client.delete("/api/v1/users/me")
        assert r.status_code == 200
        assert "deleted" in r.get_json().get("message", "").lower()
