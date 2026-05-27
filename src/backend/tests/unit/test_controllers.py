from unittest.mock import MagicMock

import pytest

from participium.controllers.auth_controller import AuthController


pytestmark = pytest.mark.unit


@pytest.fixture
def bundle():
    auth_service = MagicMock()
    controller = AuthController(auth_service)

    return {
        "controller": controller,
        "auth_service": auth_service,
    }


def test_register_calls_service(bundle):
    controller = bundle["controller"]
    auth_service = bundle["auth_service"]

    payload = {"username": "test"}

    controller.register(payload)

    auth_service.register_user.assert_called_once_with(payload, None)


def test_verify_email_calls_service(bundle):
    controller = bundle["controller"]
    auth_service = bundle["auth_service"]

    controller.verify_email("abc123")

    auth_service.verify_email.assert_called_once_with("abc123")


def test_login_calls_service(bundle):
    controller = bundle["controller"]
    auth_service = bundle["auth_service"]

    controller.login("user@test.com", "password123")

    auth_service.authenticate.assert_called_once_with("user@test.com", "password123")