from __future__ import annotations

import pytest

from werkzeug.datastructures import FileStorage

from participium.core.exceptions import ValidationError
from participium.models.user import User
from participium.services.user_service import UserService


SEED_USER = User(
    id=401,
    username="anna.verdi",
    first_name="Anna",
    last_name="Verdi",
    email="anna.verdi@example.com",
    password_hash="HASHED_PASSWORD_401",
    is_active=True,
    is_email_verified=True,
    email_notifications_enabled=True,
)

OTHER_USER = User(
    id=402,
    username="paolo.gialli",
    first_name="Paolo",
    last_name="Gialli",
    email="paolo.gialli@example.com",
    password_hash="HASHED_PASSWORD_402",
    is_active=True,
    is_email_verified=True,
)

PROFILE_PICTURE = FileStorage(
    filename="avatar.png",
    content_type="image/png",
)


@pytest.fixture
def seed_update_profile_data() -> None:
    # Populate the system with the users needed by
    # `UserService.update_profile`.
    #
    # Suggested dataset:
    # - `SEED_USER` (the user being updated)
    # - `OTHER_USER` (used to test the duplicate-username case)
    pass


@pytest.mark.skip(reason="Disabled.")
def test_update_profile_no_changes(seed_update_profile_data: None) -> None:
    user_service = UserService()

    result = user_service.update_profile(SEED_USER)

    assert isinstance(result, User)
    assert result.id == SEED_USER.id
    assert result.username == SEED_USER.username
    assert result.first_name == SEED_USER.first_name
    assert result.last_name == SEED_USER.last_name
    assert result.email_notifications_enabled == SEED_USER.email_notifications_enabled


@pytest.mark.skip(reason="Disabled.")
def test_update_profile_username_change(seed_update_profile_data: None) -> None:
    user_service = UserService()
    new_username = "anna.v"

    result = user_service.update_profile(SEED_USER, username=new_username)

    assert isinstance(result, User)
    assert result.username == new_username


@pytest.mark.skip(reason="Disabled.")
def test_update_profile_username_already_used(seed_update_profile_data: None) -> None:
    user_service = UserService()

    with pytest.raises(ValidationError):
        user_service.update_profile(SEED_USER, username=OTHER_USER.username)


@pytest.mark.skip(reason="Disabled.")
def test_update_profile_first_and_last_name(seed_update_profile_data: None) -> None:
    user_service = UserService()

    result = user_service.update_profile(
        SEED_USER,
        first_name="Annamaria",
        last_name="Verdi-Rossi",
    )

    assert isinstance(result, User)
    assert result.first_name == "Annamaria"
    assert result.last_name == "Verdi-Rossi"


@pytest.mark.skip(reason="Disabled.")
def test_update_profile_email_notifications_disabled(seed_update_profile_data: None) -> None:
    user_service = UserService()

    result = user_service.update_profile(SEED_USER, email_notifications_enabled=False)

    assert isinstance(result, User)
    assert result.email_notifications_enabled is False


@pytest.mark.skip(reason="Disabled.")
def test_update_profile_picture(seed_update_profile_data: None) -> None:
    user_service = UserService()

    result = user_service.update_profile(SEED_USER, profile_picture=PROFILE_PICTURE)

    assert isinstance(result, User)
    assert result.profile_picture_path is not None


@pytest.mark.skip(reason="Disabled.")
def test_update_profile_username_unchanged(seed_update_profile_data: None) -> None:
    # Passing the user's current username should not be treated as a duplicate.
    user_service = UserService()

    result = user_service.update_profile(SEED_USER, username=SEED_USER.username)

    assert isinstance(result, User)
    assert result.username == SEED_USER.username
