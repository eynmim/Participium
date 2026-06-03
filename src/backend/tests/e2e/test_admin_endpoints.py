"""End-to-end tests for the admin API surface.

Owner: Ali Mansouri (s361272)

Covers ``/api/v1/admin/...`` routes:
  - list / create / update users
  - list / create / update categories
  - admin statistics
  - role-based access control for non-admin users

The file is intentionally self-contained: it bundles the small set of helpers
and fixtures it needs (``app``, ``client``, ``_seed_user``, ``_seed_category``,
``_login``) so it can be moved or run independently of the other E2E classes.
If the team later consolidates everything into a single ``test_api_flows.py``,
these helpers should be deduplicated.
"""

from __future__ import annotations

import pytest
from flask.testing import FlaskClient

from participium import create_app
from participium.core.security import hash_password
from participium.database import close_connection, get_session
from participium.models.category import Category
from participium.models.enums import Role
from participium.models.user import User


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# Admin endpoints
# ---------------------------------------------------------------------------

@pytest.mark.e2e
class TestAdminEndpoints:
    def _logged_in_admin(self, app, client, username="admin_user"):
        _seed_user(app, username=username, email=f"{username}@example.com", role=Role.ADMIN)
        _login(client, username)

    def test_admin_list_users(self, app, client):
        self._logged_in_admin(app, client)
        _seed_user(app, username="extra_user", email="extra@example.com")

        response = client.get("/api/v1/admin/users")

        assert response.status_code == 200
        assert isinstance(response.get_json(), list)

    def test_admin_create_user(self, app, client):
        self._logged_in_admin(app, client)

        response = client.post("/api/v1/admin/users", json={
            "username": "newstaff",
            "first_name": "Staff",
            "last_name": "Member",
            "email": "staff@example.com",
            "password": "pw123",
            "role": "citizen",
        })

        assert response.status_code == 201
        assert response.get_json()["username"] == "newstaff"

    def test_admin_create_user_invalid_returns_400(self, app, client):
        self._logged_in_admin(app, client)

        response = client.post("/api/v1/admin/users", json={"username": "incomplete"})

        assert response.status_code == 400

    def test_admin_update_user(self, app, client):
        self._logged_in_admin(app, client)
        target_id = _seed_user(app, username="to_update", email="toupdate@example.com")

        response = client.put(f"/api/v1/admin/users/{target_id}", json={
            "first_name": "Renamed",
            "role": "citizen",
        })

        assert response.status_code == 200
        assert response.get_json()["first_name"] == "Renamed"

    def test_admin_update_nonexistent_user_returns_404(self, app, client):
        self._logged_in_admin(app, client)

        response = client.put("/api/v1/admin/users/99999", json={"role": "citizen"})

        assert response.status_code == 404

    def test_admin_list_categories(self, app, client):
        self._logged_in_admin(app, client)
        _seed_category(app, "Admin Cat")

        response = client.get("/api/v1/admin/categories")

        assert response.status_code == 200
        assert any(c["name"] == "Admin Cat" for c in response.get_json())

    def test_admin_create_category(self, app, client):
        self._logged_in_admin(app, client)

        response = client.post("/api/v1/admin/categories", json={"name": "New Category"})

        assert response.status_code == 201
        assert response.get_json()["name"] == "New Category"

    def test_admin_create_category_duplicate_returns_400(self, app, client):
        self._logged_in_admin(app, client)
        _seed_category(app, "Dup Cat")

        response = client.post("/api/v1/admin/categories", json={"name": "Dup Cat"})

        assert response.status_code == 400

    def test_admin_update_category(self, app, client):
        self._logged_in_admin(app, client)
        cat_id = _seed_category(app, "Old Name")

        response = client.put(f"/api/v1/admin/categories/{cat_id}", json={
            "name": "New Name",
            "is_active": True,
        })

        assert response.status_code == 200
        assert response.get_json()["name"] == "New Name"

    def test_admin_update_nonexistent_category_returns_404(self, app, client):
        self._logged_in_admin(app, client)

        response = client.put("/api/v1/admin/categories/99999", json={"name": "X"})

        assert response.status_code == 404

    def test_admin_stats(self, app, client):
        self._logged_in_admin(app, client)

        response = client.get("/api/v1/admin/stats")

        assert response.status_code == 200
        assert isinstance(response.get_json(), dict)

    def test_non_admin_cannot_access_admin_route(self, app, client):
        _seed_user(app, username="plain_citizen", email="plain@example.com")
        _login(client, "plain_citizen")

        response = client.get("/api/v1/admin/users")

        assert response.status_code == 403

    def test_admin_create_operator_user(self, app, client):
        self._logged_in_admin(app, client)
        cat_id = _seed_category(app, "Water Network")

        response = client.post("/api/v1/admin/users", json={
            "username": "op_created",
            "first_name": "Op",
            "last_name": "Created",
            "email": "op_created@example.com",
            "password": "pw123",
            "role": "operator",
            "category_id": cat_id,
        })

        assert response.status_code == 201
        assert response.get_json()["role"] == "operator"
