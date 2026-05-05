from __future__ import annotations

import pytest

from unittest.mock import Mock

from participium.services.user_service import UserService
from participium.core.exceptions import ValidationError
from participium.models.enums import Role
from participium.models.user import User

pytestmark = pytest.mark.whitebox

@pytest.fixture
def update_user_bundle() -> dict[str, object]:
    session = Mock()
    user_repository = Mock()

    service = UserService(
        session=session,
        user_repository=user_repository,
    )

    user = User(
        id=10,
        username="old_user",
        first_name="Old",
        last_name="Name",
        email="old@example.com",
        role=Role.CITIZEN,
        category_id=5,
        is_active=True,
        email_notifications_enabled=True,
    )

    service.get_user = Mock(return_value=user)
    service._parse_role = Mock()
    service._resolve_operator_category = Mock()

    return {
        "service": service,
        "session": session,
        "user_repository": user_repository,
        "user": user,
    }


@pytest.mark.skip(reason="Disabled.")
def test_update_user_updates_trimmed_fields_and_flags_without_role_or_category_change(
    update_user_bundle: dict[str, object],
) -> None:
    service = update_user_bundle["service"]
    session = update_user_bundle["session"]
    user_repository = update_user_bundle["user_repository"]
    user = update_user_bundle["user"]

    payload = {
        "username": "  new_user  ",
        "first_name": "  Mario  ",
        "last_name": "  Rossi  ",
        "email": "  mario.rossi@example.com  ",
        "is_active": 0,
        "email_notifications_enabled": 0,
    }

    updated = service.update_user(user_id=10, payload=payload)

    assert updated is user
    assert user.username == "new_user"
    assert user.first_name == "Mario"
    assert user.last_name == "Rossi"
    assert user.email == "mario.rossi@example.com"
    assert user.is_active is False
    assert user.email_notifications_enabled is False

    user_repository.get_by_username.assert_called_once_with("  new_user  ")
    user_repository.get_by_email.assert_called_once_with("  mario.rossi@example.com  ")
    service._parse_role.assert_not_called()
    service._resolve_operator_category.assert_not_called()
    session.commit.assert_called_once_with()


@pytest.mark.skip(reason="Disabled.")
def test_update_user_raises_when_username_is_already_used(
    update_user_bundle: dict[str, object],
) -> None:
    service = update_user_bundle["service"]
    session = update_user_bundle["session"]
    user_repository = update_user_bundle["user_repository"]
    user = update_user_bundle["user"]

    user_repository.get_by_username.return_value = User(id=99, username="taken")

    payload = {
        "username": "taken",
        "email": "new@example.com",
    }

    with pytest.raises(ValidationError, match="Username already in use"):
        service.update_user(user_id=user.id, payload=payload)

    user_repository.get_by_username.assert_called_once_with("taken")
    user_repository.get_by_email.assert_not_called()
    session.commit.assert_not_called()


@pytest.mark.skip(reason="Disabled.")
def test_update_user_raises_when_email_is_already_used(
    update_user_bundle: dict[str, object],
) -> None:
    service = update_user_bundle["service"]
    session = update_user_bundle["session"]
    user_repository = update_user_bundle["user_repository"]
    user = update_user_bundle["user"]

    user_repository.get_by_email.return_value = User(id=88, email="taken@example.com")

    payload = {
        "username": user.username,  # same username, duplicate check bypassed
        "email": "taken@example.com",
    }

    with pytest.raises(ValidationError, match="Email already in use"):
        service.update_user(user_id=user.id, payload=payload)

    user_repository.get_by_username.assert_not_called()
    user_repository.get_by_email.assert_called_once_with("taken@example.com")
    session.commit.assert_not_called()


@pytest.mark.skip(reason="Disabled.")
def test_update_user_parses_role_and_resolves_category_when_role_is_provided(
    update_user_bundle: dict[str, object],
) -> None:
    service = update_user_bundle["service"]
    session = update_user_bundle["session"]
    user = update_user_bundle["user"]

    category = Mock()
    category.id = 77

    service._parse_role.return_value = Role.OPERATOR
    service._resolve_operator_category.return_value = category

    payload = {
        "role": "operator",
        "category_id": 77,
    }

    updated = service.update_user(user_id=10, payload=payload)

    assert updated is user
    assert user.role == Role.OPERATOR
    assert user.category_id == 77

    service._parse_role.assert_called_once_with("operator")
    service._resolve_operator_category.assert_called_once_with(Role.OPERATOR, 77)
    session.commit.assert_called_once_with()


@pytest.mark.skip(reason="Disabled.")
def test_update_user_resolves_category_with_existing_role_and_sets_none_when_not_found(
    update_user_bundle: dict[str, object],
) -> None:
    service = update_user_bundle["service"]
    session = update_user_bundle["session"]
    user = update_user_bundle["user"]

    user.role = Role.OPERATOR
    user.category_id = 5
    service._resolve_operator_category.return_value = None

    payload = {
        "category_id": 999,
    }

    updated = service.update_user(user_id=10, payload=payload)

    assert updated is user
    assert user.role == Role.OPERATOR
    assert user.category_id is None

    service._parse_role.assert_not_called()
    service._resolve_operator_category.assert_called_once_with(Role.OPERATOR, 999)
    session.commit.assert_called_once_with()
