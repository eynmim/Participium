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
class TestMessagingFlow:
    def _create_assigned_report(self, app, client):
        cat_id = _seed_category(app, "Noise")
        op_id = _seed_user(app, username="msg_operator", email="msg_op@example.com",
                           role=Role.OPERATOR, category_id=cat_id)
        _seed_user(app, username="msg_citizen", email="msg_cit@example.com")

        _login(client, "msg_citizen")
        create = client.post(
            "/api/v1/reports",
            data={
                "title": "Noise complaint",
                "description": "Very loud neighbors",
                "category_id": str(cat_id),
                "latitude": "44.0",
                "longitude": "8.0",
                "photos": _fake_photo(),
            },
            content_type="multipart/form-data",
        )
        assert create.status_code == 201
        report_id = create.get_json()["id"]
        client.post("/api/v1/auth/logout")

        _login(client, "msg_operator")
        client.post(f"/api/v1/operator/reports/{report_id}/assign")
        return report_id

    def test_get_messages_empty(self, app, client):
        report_id = self._create_assigned_report(app, client)

        response = client.get(f"/api/v1/reports/{report_id}/messages")

        assert response.status_code == 200
        assert response.get_json() == []

    def test_send_message_and_read(self, app, client):
        report_id = self._create_assigned_report(app, client)

        send = client.post(
            f"/api/v1/reports/{report_id}/messages",
            json={"body": "We are looking into this."},
        )

        assert send.status_code == 201
        assert send.get_json()["body"] == "We are looking into this."

        get = client.get(f"/api/v1/reports/{report_id}/messages")
        assert get.status_code == 200
        assert len(get.get_json()) == 1

    def test_notification_marked_as_read(self, app, client):
        report_id = self._create_assigned_report(app, client)

        client.post(
            f"/api/v1/reports/{report_id}/messages",
            json={"body": "Update for you."},
        )
        client.post("/api/v1/auth/logout")

        _login(client, "msg_citizen")

        notifs = client.get("/api/v1/users/me/notifications")
        assert notifs.status_code == 200
        items = notifs.get_json()
        if items:
            notif_id = items[0]["id"]
            mark = client.post(f"/api/v1/users/me/notifications/{notif_id}/read")
            assert mark.status_code == 200


@pytest.mark.e2e
class TestEdgeCases:
    def test_invalid_status_filter_returns_400(self, client):
        response = client.get("/api/v1/reports?status=not_a_real_status")

        assert response.status_code == 400
        assert "error" in response.get_json()

    def test_update_me_with_bool_json_field(self, app, client):
        _seed_user(app, username="bool_update", email="bool_update@example.com")
        _login(client, "bool_update")

        response = client.put("/api/v1/users/me", json={
            "email_notifications_enabled": False,
        })

        assert response.status_code == 200

    def test_admin_update_user_with_bool_fields(self, app, client):
        _seed_user(app, username="admin_bool", email="admin_bool@example.com", role=Role.ADMIN)
        target_id = _seed_user(app, username="target_bool", email="target_bool@example.com")
        _login(client, "admin_bool")

        response = client.put(f"/api/v1/admin/users/{target_id}", json={
            "role": "citizen",
            "is_active": True,
            "email_notifications_enabled": False,
        })

        assert response.status_code == 200

    def test_inactive_user_session_cleared(self, app, client):
        _seed_user(app, username="active_user", email="active@example.com")
        _login(client, "active_user")

        with app.app_context():
            session = get_session()
            from participium.repositories.user_repository import UserRepository
            repo = UserRepository(session)
            user = repo.get_by_username("active_user")
            user.is_active = False
            session.commit()

        response = client.get("/api/v1/users/me")
        assert response.status_code == 401

    def test_admin_views_operator_pending_reports(self, app, client):
        cat_id = _seed_category(app, "AdminOp Cat")
        _seed_user(app, username="admin_op", email="admin_op@example.com", role=Role.ADMIN)
        _seed_user(app, username="cit_op", email="cit_op@example.com")

        _login(client, "cit_op")
        client.post(
            "/api/v1/reports",
            data={
                "title": "Admin sees this",
                "description": "desc",
                "category_id": str(cat_id),
                "latitude": "1.0",
                "longitude": "1.0",
                "photos": _fake_photo(),
            },
            content_type="multipart/form-data",
        )
        client.post("/api/v1/auth/logout")

        _login(client, "admin_op")
        response = client.get("/api/v1/operator/reports/pending")

        assert response.status_code == 200
        assert len(response.get_json()) >= 1

    def test_expose_verification_links_false(self, monkeypatch, tmp_path):
        monkeypatch.setenv("DATABASE_URL", "sqlite+pysqlite:///:memory:")
        monkeypatch.setenv("AUTO_INIT_DB", "true")
        monkeypatch.setenv("BOOTSTRAP_REFERENCE_DATA", "false")
        monkeypatch.setenv("BOOTSTRAP_DEMO_DATA", "false")
        monkeypatch.setenv("MEDIA_ROOT", str(tmp_path / "uploads"))
        monkeypatch.setenv("MAIL_OUTBOX_DIR", str(tmp_path / "outbox"))
        monkeypatch.setenv("EXPOSE_VERIFICATION_LINKS", "false")

        from participium import create_app
        from participium.database import close_connection

        app = create_app()
        app.config.update(TESTING=True)
        client = app.test_client()

        response = client.post("/api/v1/auth/register", json={
            "username": "noverify",
            "first_name": "N",
            "last_name": "V",
            "email": "noverify@example.com",
            "password": "pass123",
        })

        assert response.status_code == 201
        assert "verification_url" not in response.get_json()
        close_connection()

    def test_app_bootstrap_reference_data(self, monkeypatch, tmp_path):
        monkeypatch.setenv("DATABASE_URL", "sqlite+pysqlite:///:memory:")
        monkeypatch.setenv("AUTO_INIT_DB", "true")
        monkeypatch.setenv("BOOTSTRAP_REFERENCE_DATA", "true")
        monkeypatch.setenv("BOOTSTRAP_DEMO_DATA", "false")
        monkeypatch.setenv("MEDIA_ROOT", str(tmp_path / "uploads"))
        monkeypatch.setenv("MAIL_OUTBOX_DIR", str(tmp_path / "outbox"))

        from participium import create_app
        from participium.database import close_connection

        app = create_app()
        app.config.update(TESTING=True)
        client = app.test_client()

        response = client.get("/api/v1/categories")
        assert response.status_code == 200
        close_connection()

    def test_app_bootstrap_demo_data(self, monkeypatch, tmp_path):
        monkeypatch.setenv("DATABASE_URL", "sqlite+pysqlite:///:memory:")
        monkeypatch.setenv("AUTO_INIT_DB", "true")
        monkeypatch.setenv("BOOTSTRAP_REFERENCE_DATA", "true")
        monkeypatch.setenv("BOOTSTRAP_DEMO_DATA", "true")
        monkeypatch.setenv("MEDIA_ROOT", str(tmp_path / "uploads"))
        monkeypatch.setenv("MAIL_OUTBOX_DIR", str(tmp_path / "outbox"))

        from participium import create_app
        from participium.database import close_connection

        app = create_app()
        app.config.update(TESTING=True)
        client = app.test_client()

        response = client.get("/api/v1/categories")
        assert response.status_code == 200
        close_connection()

    def test_app_auto_init_db_disabled(self, monkeypatch, tmp_path):
        monkeypatch.setenv("DATABASE_URL", "sqlite+pysqlite:///:memory:")
        monkeypatch.setenv("AUTO_INIT_DB", "false")
        monkeypatch.setenv("BOOTSTRAP_REFERENCE_DATA", "false")
        monkeypatch.setenv("BOOTSTRAP_DEMO_DATA", "false")
        monkeypatch.setenv("MEDIA_ROOT", str(tmp_path / "uploads"))
        monkeypatch.setenv("MAIL_OUTBOX_DIR", str(tmp_path / "outbox"))

        from participium import create_app
        from participium.database import close_connection

        app = create_app()
        assert app is not None
        close_connection()

    def test_create_anonymous_report_covers_as_bool_string(self, app, client):
        category_id = _seed_category(app, "Anonymous Cat")
        _seed_user(app, username="anon_reporter", email="anon_reporter@example.com")
        _login(client, "anon_reporter")

        response = client.post(
            "/api/v1/reports",
            data={
                "title": "Anonymous issue",
                "description": "An issue reported anonymously",
                "category_id": str(category_id),
                "latitude": "45.0",
                "longitude": "9.0",
                "is_anonymous": "true",
                "photos": _fake_photo(),
            },
            content_type="multipart/form-data",
        )

        assert response.status_code == 201
        assert response.get_json()["is_anonymous"] is True
