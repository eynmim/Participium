import pytest
import sqlalchemy as sa

from datetime import timedelta

from participium.core.exceptions import AuthenticationError, ValidationError
from participium.core.utils import utcnow
from participium.models.enums import Role
from participium.models.token import EmailVerificationToken
from tests.integration.conftest import make_user


pytestmark = pytest.mark.integration


class TestRegisterUser:
    def test_creates_user_and_token(self, auth_service, db_session, token_repo):
        user, url = auth_service.register_user(
            {
                "username": "newcitizen",
                "first_name": "New",
                "last_name": "Citizen",
                "email": "new@example.com",
                "password": "password123",
            },
            verification_base_url="http://localhost:5050/api/v1/auth/verify",
        )

        assert user.id is not None
        assert user.username == "newcitizen"
        assert user.role == Role.CITIZEN
        assert user.is_email_verified is False
        assert url is not None

        token_obj = db_session.scalars(
            sa.select(EmailVerificationToken).where(
                EmailVerificationToken.user_id == user.id
            )
        ).first()

        assert token_obj is not None

        token = token_repo.get_by_token(token_obj.token)
        assert token is not None

    def test_missing_fields_raises(self, auth_service):
        with pytest.raises(ValidationError, match="Missing"):
            auth_service.register_user({
                "username": "x"
            })

    def test_duplicate_username_raises(self, auth_service, db_session):
        make_user(
            db_session,
            username="taken",
            email="a@example.com",
        )

        with pytest.raises(ValidationError, match="Username already in use"):
            auth_service.register_user({
                "username": "taken",
                "first_name": "A",
                "last_name": "B",
                "email": "other@example.com",
                "password": "pw",
            })

    def test_duplicate_email_raises(self, auth_service, db_session):
        make_user(
            db_session,
            username="user1",
            email="taken@example.com",
        )

        with pytest.raises(ValidationError, match="Email already in use"):
            auth_service.register_user({
                "username": "newname",
                "first_name": "A",
                "last_name": "B",
                "email": "taken@example.com",
                "password": "pw",
            })

    def test_email_stripped_and_lowercased(self, auth_service):
        user, _ = auth_service.register_user({
            "username": "u1",
            "first_name": "F",
            "last_name": "L",
            "email": " TEST@Example.COM ",
            "password": "pw",
        })

        assert user.email == "test@example.com"


class TestVerifyEmail:
    def test_valid_token_verifies_user(self, auth_service, db_session):
        user, _ = auth_service.register_user({
            "username": "toverify",
            "first_name": "F",
            "last_name": "L",
            "email": "verify@example.com",
            "password": "pw",
        })

        token_obj = db_session.scalars(
            sa.select(EmailVerificationToken).where(
                EmailVerificationToken.user_id == user.id
            )
        ).first()

        assert token_obj is not None

        result = auth_service.verify_email(token_obj.token)

        assert result.is_email_verified is True
        assert token_obj.is_used is True

    def test_nonexistent_token_raises(self, auth_service):
        with pytest.raises(ValidationError, match="invalid"):
            auth_service.verify_email("no-such-token")

    def test_expired_token_raises(self, auth_service, db_session):
        user, _ = auth_service.register_user({
            "username": "expiry",
            "first_name": "F",
            "last_name": "L",
            "email": "expiry@example.com",
            "password": "pw",
        })

        token_obj = db_session.scalars(
            sa.select(EmailVerificationToken).where(
                EmailVerificationToken.user_id == user.id
            )
        ).first()

        assert token_obj is not None

        token_obj.expires_at = utcnow() - timedelta(hours=1)
        db_session.commit()

        with pytest.raises(ValidationError, match="expired"):
            auth_service.verify_email(token_obj.token)


class TestAuthenticate:
    def test_success_with_username(self, auth_service, db_session):
        make_user(
            db_session,
            username="login_user",
            email="login@example.com",
        )

        result = auth_service.authenticate("login_user", "pass123")

        assert result.username == "login_user"

    def test_success_with_email(self, auth_service, db_session):
        make_user(
            db_session,
            username="em_user",
            email="email_login@example.com",
        )

        result = auth_service.authenticate("email_login@example.com", "pass123")

        assert result.email == "email_login@example.com"

    def test_wrong_password_raises(self, auth_service, db_session):
        make_user(
            db_session,
            username="wp_user",
            email="wp@example.com",
        )

        with pytest.raises(AuthenticationError):
            auth_service.authenticate("wp_user", "wrong")

    def test_inactive_user_raises(self, auth_service, db_session):
        make_user(
            db_session,
            username="inactive",
            email="inactive@e.com",
            is_active=False,
        )

        with pytest.raises(AuthenticationError):
            auth_service.authenticate("inactive", "pass123")

    def test_unverified_email_raises(self, auth_service, db_session):
        make_user(
            db_session,
            username="unverified",
            email="unverified@e.com",
            is_email_verified=False,
        )

        with pytest.raises(AuthenticationError, match="verification"):
            auth_service.authenticate("unverified", "pass123")