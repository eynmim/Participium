from unittest.mock import MagicMock

import pytest

from participium.core.exceptions import ValidationError, NotFoundError
from participium.models.enums import Role
from participium.models.user import User
from participium.services.user_service import UserService


pytestmark = pytest.mark.unit


@pytest.fixture
def bundle():
    session = MagicMock()
    user_repo = MagicMock()
    category_repo = MagicMock()
    token_repo = MagicMock()
    notification_repo = MagicMock()
    storage_service = MagicMock()

    service = UserService(
        session=session,
        user_repository=user_repo,
        category_repository=category_repo,
        token_repository=token_repo,
        notification_repository=notification_repo,
        storage_service=storage_service,
    )

    return {
        "service": service,
        "session": session,
        "user_repo": user_repo,
        "category_repo": category_repo,
        "token_repo": token_repo,
        "notification_repo": notification_repo,
        "storage_service": storage_service,
    }


def _make_user(**kwargs):
    defaults = {
        "id": 1,
        "username": "user1",
        "first_name": "Test",
        "last_name": "User",
        "email": "test@example.com",
        "role": Role.CITIZEN,
        "is_active": True,
    }

    defaults.update(kwargs)

    user = MagicMock(spec=User)

    for key, value in defaults.items():
        setattr(user, key, value)

    return user


class TestCreateUser:
    def test_success_creates_user(self, bundle):
        service = bundle["service"]
        user_repo = bundle["user_repo"]

        user_repo.get_by_username.return_value = None
        user_repo.get_by_email.return_value = None

        user = service.create_user({
            "username": "newuser",
            "first_name": "New",
            "last_name": "User",
            "email": "new@example.com",
            "password": "pass123",
            "role": "citizen",
        })

        assert user.username == "newuser"
        assert user.email == "new@example.com"
        assert user.role == Role.CITIZEN
        user_repo.add.assert_called_once()

    def test_missing_fields_raise(self, bundle):
        service = bundle["service"]

        with pytest.raises(ValidationError):
            service.create_user({"username": "x"})

    def test_duplicate_username_raises(self, bundle):
        service = bundle["service"]
        user_repo = bundle["user_repo"]

        user_repo.get_by_username.return_value = _make_user()

        with pytest.raises(ValidationError):
            service.create_user({
                "username": "taken",
                "first_name": "A",
                "last_name": "B",
                "email": "a@b.com",
                "password": "pw",
                "role": "citizen",
            })


class TestGetUser:
    def test_get_existing_user(self, bundle):
        service = bundle["service"]
        user_repo = bundle["user_repo"]

        user = _make_user()
        user_repo.get_by_id.return_value = user

        result = service.get_user(1)

        assert result == user

    def test_user_not_found(self, bundle):
        service = bundle["service"]
        user_repo = bundle["user_repo"]

        user_repo.get_by_id.return_value = None

        with pytest.raises(NotFoundError):
            service.get_user(999)


class TestUpdateProfile:
    def test_updates_username(self, bundle):
        service = bundle["service"]
        user_repo = bundle["user_repo"]

        user_repo.get_by_username.return_value = None

        user = _make_user(username="old")

        result = service.update_profile(user, username="newname")

        assert result.username == "newname"

    def test_duplicate_username_raises(self, bundle):
        service = bundle["service"]
        user_repo = bundle["user_repo"]

        user = _make_user(username="old")
        user_repo.get_by_username.return_value = _make_user()

        with pytest.raises(ValidationError):
            service.update_profile(user, username="taken")