from datetime import timedelta
from unittest.mock import MagicMock

import pytest

from participium.core.exceptions import AuthenticationError, ValidationError
from participium.core.security import hash_password
from participium.core.utils import utcnow
from participium.models.enums import Role
from participium.models.token import EmailVerificationToken
from participium.models.user import User
from participium.services.auth_service import AuthService


pytestmark = pytest.mark.unit


@pytest.fixture
def bundle():
    session = MagicMock()
    user_repo = MagicMock()
    token_repo = MagicMock()
    email_gw = MagicMock()

    service = AuthService(
        session=session,
        user_repository=user_repo,
        token_repository=token_repo,
        email_gateway=email_gw,
    )

    return {
        "service": service,
        "session": session,
        "user_repo": user_repo,
        "token_repo": token_repo,
        "email_gw": email_gw,
    }


def _make_user(**kwargs):
    defaults = {
        "id": 1,
        "username": "citizen1",
        "email": "citizen@example.com",
        "password_hash": hash_password("pass123"),
        "role": Role.CITIZEN,
        "is_active": True,
        "is_email_verified": True,
    }

    defaults.update(kwargs)

    user = MagicMock(spec=User)

    for key, value in defaults.items():
        setattr(user, key, value)

    return user


class TestRegisterUser:
    def test_success_creates_user_and_token(self, bundle):
        service = bundle["service"]
        user_repo = bundle["user_repo"]
        token_repo = bundle["token_repo"]
        session = bundle["session"]

        user_repo.get_by_username.return_value = None
        user_repo.get_by_email.return_value = None

        user, url = service.register_user({
            "username": "newuser",
            "first_name": "New",
            "last_name": "User",
            "email": "new@example.com",
            "password": "pass123",
        })

        assert user is not None
        assert user.username == "newuser"
        assert user.email == "new@example.com"
        assert user.role == Role.CITIZEN
        assert user.is_email_verified is False

        user_repo.add.assert_called_once()
        token_repo.add.assert_called_once()
        session.commit.assert_called()

    def test_missing_field_raises_validation_error(self, bundle):
        service = bundle["service"]

        with pytest.raises(ValidationError, match="Missing required fields"):
            service.register_user({
                "username": "x",
                "first_name": "X",
                "last_name": "X",
                "email": "x@x.com",
            })

    def test_duplicate_username_raises(self, bundle):
        service = bundle["service"]
        user_repo = bundle["user_repo"]

        user_repo.get_by_username.return_value = _make_user()

        with pytest.raises(ValidationError, match="Username already in use"):
            service.register_user({
                "username": "taken",
                "first_name": "A",
                "last_name": "B",
                "email": "a@b.com",
                "password": "pw",
            })

    def test_duplicate_email_raises(self, bundle):
        service = bundle["service"]
        user_repo = bundle["user_repo"]

        user_repo.get_by_username.return_value = None
        user_repo.get_by_email.return_value = _make_user()

        with pytest.raises(ValidationError, match="Email already in use"):
            service.register_user({
                "username": "newone",
                "first_name": "A",
                "last_name": "B",
                "email": "taken@example.com",
                "password": "pw",
            })

    def test_with_verification_url_sends_email(self, bundle):
        service = bundle["service"]
        user_repo = bundle["user_repo"]
        email_gw = bundle["email_gw"]

        user_repo.get_by_username.return_value = None
        user_repo.get_by_email.return_value = None

        user, url = service.register_user(
            {
                "username": "u",
                "first_name": "F",
                "last_name": "L",
                "email": "e@example.com",
                "password": "p",
            },
            verification_base_url="http://localhost/verify",
        )

        assert user is not None
        assert url is not None
        email_gw.send.assert_called_once()

    def test_without_verification_url_no_email_sent(self, bundle):
        service = bundle["service"]
        user_repo = bundle["user_repo"]
        email_gw = bundle["email_gw"]

        user_repo.get_by_username.return_value = None
        user_repo.get_by_email.return_value = None

        user, url = service.register_user({
            "username": "u",
            "first_name": "F",
            "last_name": "L",
            "email": "e@example.com",
            "password": "p",
        })

        assert user is not None
        email_gw.send.assert_not_called()


class TestVerifyEmail:
    def test_valid_token_verifies_user(self, bundle):
        service = bundle["service"]
        token_repo = bundle["token_repo"]
        session = bundle["session"]

        user = _make_user(is_email_verified=False)

        token = MagicMock(spec=EmailVerificationToken)
        token.is_used = False
        token.expires_at = utcnow() + timedelta(hours=1)
        token.user = user

        token_repo.get_by_token.return_value = token

        result = service.verify_email("valid-token")

        assert result is user
        assert token.is_used is True
        assert user.is_email_verified is True
        session.commit.assert_called()

    def test_missing_token_raises(self, bundle):
        service = bundle["service"]
        token_repo = bundle["token_repo"]

        token_repo.get_by_token.return_value = None

        with pytest.raises(ValidationError, match="invalid"):
            service.verify_email("bad-token")

    def test_used_token_raises(self, bundle):
        service = bundle["service"]
        token_repo = bundle["token_repo"]

        token = MagicMock(spec=EmailVerificationToken)
        token.is_used = True

        token_repo.get_by_token.return_value = token

        with pytest.raises(ValidationError, match="invalid"):
            service.verify_email("used-token")

    def test_expired_token_raises(self, bundle):
        service = bundle["service"]
        token_repo = bundle["token_repo"]

        token = MagicMock(spec=EmailVerificationToken)
        token.is_used = False
        token.expires_at = utcnow() - timedelta(hours=1)

        token_repo.get_by_token.return_value = token

        with pytest.raises(ValidationError, match="expired"):
            service.verify_email("expired-token")


class TestAuthenticate:
    def test_success_returns_user(self, bundle):
        service = bundle["service"]
        user_repo = bundle["user_repo"]

        user = _make_user(
            password_hash=hash_password("pass123"),
            is_active=True,
            is_email_verified=True,
        )

        user_repo.get_by_username_or_email.return_value = user

        result = service.authenticate("citizen1", "pass123")

        assert result is user

    def test_wrong_password_raises(self, bundle):
        service = bundle["service"]
        user_repo = bundle["user_repo"]

        user = _make_user(
            password_hash=hash_password("correct"),
            is_active=True,
            is_email_verified=True,
        )

        user_repo.get_by_username_or_email.return_value = user

        with pytest.raises(AuthenticationError, match="Invalid credentials"):
            service.authenticate("citizen1", "wrong")

    def test_unknown_user_raises(self, bundle):
        service = bundle["service"]
        user_repo = bundle["user_repo"]

        user_repo.get_by_username_or_email.return_value = None

        with pytest.raises(AuthenticationError):
            service.authenticate("nobody", "pw")

    def test_inactive_user_raises(self, bundle):
        service = bundle["service"]
        user_repo = bundle["user_repo"]

        user = _make_user(
            password_hash=hash_password("pw"),
            is_active=False,
            is_email_verified=True,
        )

        user_repo.get_by_username_or_email.return_value = user

        with pytest.raises(AuthenticationError):
            service.authenticate("citizen1", "pw")

    def test_unverified_email_raises(self, bundle):
        service = bundle["service"]
        user_repo = bundle["user_repo"]

        user = _make_user(
            password_hash=hash_password("pw"),
            is_active=True,
            is_email_verified=False,
        )

        user_repo.get_by_username_or_email.return_value = user

        with pytest.raises(AuthenticationError, match="Email verification"):
            service.authenticate("citizen1", "pw")