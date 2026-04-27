from __future__ import annotations

import pytest


from participium.core.exceptions import ValidationError
from participium.models.user import User
from participium.models.enums import NotificationType
from participium.services.notification_service import NotificationService
from participium.models.notification import Notification
from participium.models.report import Report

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

VALID_REPORT = Report(
    id=401,
    title="Broken streetlight",
    description="Streetlight not working near the park",
    latitude=45.0703,
    longitude=7.6869,
    category_id=1,
    reporter_id=301,
)

@pytest.fixture
def seed_notification_data() -> None:
    # Fixture assumptions for this black-box draft:
    # - VALID_USER exists as a persisted recipient user
    # - VALID_REPORT exists as an optional related report
    # - notification creation returns a Notification when user is not None
    # - notification creation returns None when user is None
    pass


@pytest.mark.skip(reason="Disabled.")
def test_create_notification_success_system_without_report(seed_notification_data: None) -> None:
    service = NotificationService()

    notification = service.create_notification(
        user=VALID_USER,
        notification_type=NotificationType.SYSTEM,
        title="Welcome",
        body="Profile updated succcessfully",
        report=None
    )

    assert notification is not None
    assert notification.title =="Welcome"
    assert notification.body =="Profile updated successfully"
    assert notification.user == VALID_USER
    assert notification.report is None
    assert notification.type == NotificationType.SYSTEM
    assert isinstance(notification, Notification)

@pytest.mark.skip(reason="Disabled.")
def test_create_notification_success_with_related_report(seed_notification_data: None) -> None:
    service = NotificationService()

    notification = service.create_notification(
        user=VALID_USER,
        notification_type=NotificationType.STATUS_CHANGE,
        title="Report updated",
        body="Your report status changed to In Progress",
        report=VALID_REPORT,
    )

    assert isinstance(notification, Notification)
    assert notification is not None
    assert notification.user == VALID_USER
    assert notification.report == VALID_REPORT
    assert notification.type == NotificationType.STATUS_CHANGE
    assert notification.title == "Report updated"
    assert notification.body == "Your report status changed to In Progress"

@pytest.mark.skip(reason="Disabled.")
def test_create_notification_message_type_success(seed_notification_data: None) -> None:
    service = NotificationService()

    notification = service.create_notification(
        user=VALID_USER,
        notification_type=NotificationType.MESSAGE,
        title="New message",
        body="The operator sent you a message",
        report=VALID_REPORT,
    )

    assert isinstance(notification, Notification)
    assert notification is not None
    assert notification.type == NotificationType.MESSAGE
    assert notification.title == "New message"
    assert notification.body == "The operator sent you a message"


@pytest.mark.skip(reason="Disabled.")
def test_create_notification_no_user(seed_notification_data: None) -> None:
    service = NotificationService()

    result = service.crete_notification(
        user=None,
        notification_type=NotificationType.SYSTEM,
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
            notification_type=NotificationService.SYSTEM,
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






