from __future__ import annotations

import pytest


from participium.core.exceptions import ValidationError
from participium.models.user import user
from participium.models.notification import NotificationType
from participium.services.notification_service import NotificationService

VALID_USER = User(
    id=301,
    username="luca.bianchi",
    first_name="Luca",
    last_name="Bianchi",
    email="luca.bianchi@example.com",
    password_hash="HASHED_PASSWORD",
    is_active=True,
    is_email_verified=True,
)

@pytest.fixture
def seed_notification_data() -> None:
    #Pretend system has VALID_USER
    pass


@pytest.mark.skip(reason="Disabled.")
def test_create_notification_success(seed_notification_data: None) -> None:
    service = NotificationService()

    notification = service.crete_notification(
        user=VALID_USER,
        notification_type=NotificationType.GENERIC,
        title="Welcome",
        body="Profile updated succcessfully",
        report=None
    )

    assert notification is not None
    assert notification.title =="Welcome"
    assert notification.body =="Profile updated successfully"


@pytest.mark.skip(reason="Disabled.")
def test_create_notification_no_user(seed_notification_data: None) -> None:
    service = NotificationService()

    result = service.crete_notification(
        user=None,
        notification_type=NotificationType.GENERIC,
        title="Test",
        body="Test body",
        report=None
    )

    assert result is None



@pytest.mark.skip(reason="Disabled.")
def test_create_notification_empty_body(seed_notification_data: None) -> None:
    service = NotificationService()

    with pytest.raises(ValidationError):
        service.crete_notification(
            user=VALID_USER,
            notification_type=NotificationService.GENERIC,
            title="Title",
            body="",
            report=None
        )




@pytest.mark.skip(reason="Disabled.")
def test_create_notification_invalid_type(seed_notification_data: None) -> None:
    service = NotificationService()

    with pytest.raises(ValidationError):
        service.crete_notification(
            user=VALID_USER,
            notification_type="INVALID",
            title="Title",
            body="",
            report=None
        )






