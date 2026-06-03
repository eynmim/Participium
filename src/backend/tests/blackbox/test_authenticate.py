from __future__ import annotations

import pytest

from participium.core.exceptions import AuthenticationError
from participium.models.user import User
from participium.services.auth_service import AuthService


VALID_USER = User(
    id=201,
    username="mario.rossi",
    first_name="Mario",
    last_name="Rossi",
    email="mario.rossi@example.com",
    password_hash="HASHED_PASSWORD",
    is_active=True,
    is_email_verified=True,
)


@pytest.fixture
def seed_auth_data() -> None:
    # Fixture assumptions for this black-box draft:
    # - VALID_USER exists, is active, email verified, and its stored password hash
    #   corresponds to plaintext password "CorrectPassword123"
    pass


@pytest.mark.skip(reason="Disabled.")
def test_authenticate_success(seed_auth_data: None) -> None:
    auth_service = AuthService()

    user = auth_service.authenticate("mario.rossi", "CorrectPassword123")

    assert isinstance(user, User)
    assert user.username == VALID_USER.username
    assert user.email == VALID_USER.email


@pytest.mark.skip(reason="Disabled.")
def test_authenticate_wrong_password(seed_auth_data: None) -> None:
    auth_service = AuthService()

    with pytest.raises(AuthenticationError):
        auth_service.authenticate("mario.rossi", "WrongPassword")


@pytest.mark.skip(reason="Disabled.")
def test_authenticate_unknown_user(seed_auth_data: None) -> None:
    auth_service = AuthService()

    with pytest.raises(AuthenticationError):
        auth_service.authenticate("unknown_user", "password123")


@pytest.mark.skip(reason="Disabled.")
def test_authenticate_empty_identifier(seed_auth_data: None) -> None:
    auth_service = AuthService()

    with pytest.raises(AuthenticationError):
        auth_service.authenticate("", "password123")


@pytest.mark.skip(reason="Disabled.")
def test_authenticate_empty_password(seed_auth_data: None) -> None:
    auth_service = AuthService()

    with pytest.raises(AuthenticationError):
        auth_service.authenticate("mario.rossi", "")