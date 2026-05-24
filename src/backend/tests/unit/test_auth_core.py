from unittest.mock import MagicMock

import pytest

from participium.core.exceptions import ValidationError, AuthenticationError
from participium.services.auth_service import AuthService


pytestmark = pytest.mark.unit


@pytest.fixture
def bundle():
    session = MagicMock()
    user_repo = MagicMock()
    token_repo = MagicMock()
    email_gateway = MagicMock()

    service = AuthService(
        session=session,
        user_repository=user_repo,
        token_repository=token_repo,
        email_gateway=email_gateway,
    )

    return {
        "service": service,
        "user_repo": user_repo,
    }


def test_register_missing_fields(bundle):
    service = bundle["service"]

    with pytest.raises(ValidationError):
        service.register_user({"username": "test"})


def test_duplicate_username(bundle):
    service = bundle["service"]
    user_repo = bundle["user_repo"]

    user_repo.get_by_username.return_value = MagicMock()

    with pytest.raises(ValidationError):
        service.register_user({
            "username": "taken",
            "first_name": "A",
            "last_name": "B",
            "email": "a@test.com",
            "password": "123456",
        })


def test_authenticate_invalid_credentials(bundle):
    service = bundle["service"]
    user_repo = bundle["user_repo"]

    user_repo.get_by_username_or_email.return_value = None

    with pytest.raises(AuthenticationError):
        service.authenticate("user@test.com", "wrongpass")