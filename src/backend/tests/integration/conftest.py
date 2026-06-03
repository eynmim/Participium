from __future__ import annotations

from uuid import uuid4

import pytest

from participium.core.security import hash_password
from participium.database import (
    close_connection,
    create_all,
    get_session,
    open_connection,
)
from participium.gateways.email_gateway import EmailGateway
from participium.models.category import Category
from participium.models.enums import Role
from participium.models.user import User
from participium.repositories.category_repository import CategoryRepository
from participium.repositories.notification_repository import NotificationRepository
from participium.repositories.report_repository import ReportRepository
from participium.repositories.token_repository import TokenRepository
from participium.repositories.user_repository import UserRepository
from participium.services.auth_service import AuthService
from participium.services.category_service import CategoryService


# ---------------------------------------------------------------------------
# Database fixture — an isolated in-memory SQLite per test.
# ---------------------------------------------------------------------------

@pytest.fixture
def db_session(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite+pysqlite:///:memory:")
    open_connection()
    create_all()
    session = get_session()
    try:
        yield session
    finally:
        close_connection()


# ---------------------------------------------------------------------------
# Repository fixtures.
# ---------------------------------------------------------------------------

@pytest.fixture
def user_repo(db_session):
    return UserRepository(db_session)


@pytest.fixture
def token_repo(db_session):
    return TokenRepository(db_session)


@pytest.fixture
def category_repo(db_session):
    return CategoryRepository(db_session)


@pytest.fixture
def report_repo(db_session):
    return ReportRepository(db_session)


@pytest.fixture
def notification_repo(db_session):
    return NotificationRepository(db_session)


# ---------------------------------------------------------------------------
# Gateway fixtures.
# ---------------------------------------------------------------------------

@pytest.fixture
def email_gateway():
    return EmailGateway()


# ---------------------------------------------------------------------------
# Service fixtures.
# ---------------------------------------------------------------------------

@pytest.fixture
def auth_service(db_session, user_repo, token_repo, email_gateway):
    return AuthService(
        session=db_session,
        user_repository=user_repo,
        token_repository=token_repo,
        email_gateway=email_gateway,
    )


@pytest.fixture
def category_service(db_session, category_repo):
    return CategoryService(
        session=db_session,
        category_repository=category_repo,
    )


# ---------------------------------------------------------------------------
# Factory helpers.
#
# These are plain functions (not fixtures) because the team imports them
# directly:  `from tests.integration.conftest import make_user, make_category`.
# Keep their signatures stable: any change here will ripple across teammates.
# ---------------------------------------------------------------------------

DEFAULT_PASSWORD = "pass123"


def make_user(
    session,
    *,
    username: str | None = None,
    email: str | None = None,
    password: str = DEFAULT_PASSWORD,
    first_name: str = "Test",
    last_name: str = "User",
    role: Role = Role.CITIZEN,
    is_active: bool = True,
    is_email_verified: bool = True,
    email_notifications_enabled: bool = True,
    category_id: int | None = None,
) -> User:
    if username is None:
        username = f"user_{uuid4().hex[:8]}"
    if email is None:
        email = f"{username}@example.com"
    user = User(
        username=username,
        first_name=first_name,
        last_name=last_name,
        email=email,
        password_hash=hash_password(password),
        role=role,
        is_active=is_active,
        is_email_verified=is_email_verified,
        email_notifications_enabled=email_notifications_enabled,
        category_id=category_id,
    )
    session.add(user)
    session.commit()
    return user


def make_category(
    session,
    name: str | None = None,
    *,
    is_active: bool = True,
) -> Category:
    if name is None:
        name = f"Category {uuid4().hex[:8]}"
    category = Category(name=name, is_active=is_active)
    session.add(category)
    session.commit()
    return category
