from __future__ import annotations

from unittest.mock import Mock

import pytest

from participium.models.notification import Notification
from participium.services.notification_service import NotificationService


pytestmark = pytest.mark.whitebox


def _notification(*, notification_id: int, user_id: int, report_id: int | None = None, is_read: bool = False) -> Notification:
    return Notification(
        id=notification_id,
        user_id=user_id,
        report_id=report_id,
        is_read=is_read,
    )


@pytest.fixture
def notification_service_bundle() -> dict[str, object]:
    session = Mock()
    notification_repository = Mock()
    email_gateway = Mock()
    service = NotificationService(
        session=session,
        notification_repository=notification_repository,
        email_gateway=email_gateway,
    )
    return {
        "service": service,
        "session": session,
        "notification_repository": notification_repository,
    }


@pytest.fixture
def no_notifications_case(notification_service_bundle: dict[str, object]) -> dict[str, object]:
    """T1 — L1 = 0 iterations. Loop body never entered."""
    notification_service_bundle["notification_repository"].list_unread_message_notifications.return_value = []
    return notification_service_bundle


@pytest.fixture
def single_notification_with_report_id_case(notification_service_bundle: dict[str, object]) -> dict[str, object]:

    notification = _notification(notification_id=1, user_id=10, report_id=20)
    notification_service_bundle["notification_repository"].list_unread_message_notifications.return_value = [
        notification
    ]
    return notification_service_bundle


@pytest.fixture
def multiple_notifications_mixed_case(notification_service_bundle: dict[str, object]) -> dict[str, object]:
    notifications = [
        _notification(notification_id=2, user_id=10, report_id=None),  # C1=True  → N5 (skip)
        _notification(notification_id=3, user_id=10, report_id=20),    # C1=False → N6, counts[20]=1
        _notification(notification_id=4, user_id=10, report_id=20),    # C1=False → N6, counts[20]=2
        _notification(notification_id=5, user_id=10, report_id=30),    # C1=False → N6, counts[30]=1
    ]
    notification_service_bundle["notification_repository"].list_unread_message_notifications.return_value = (
        notifications
    )
    return notification_service_bundle


# T1 — loop 0 times
def test_count_unread_returns_empty_dict_when_no_notifications(
    no_notifications_case: dict[str, object],
) -> None:
    service = no_notifications_case["service"]
    notification_repository = no_notifications_case["notification_repository"]

    result = service.count_unread_message_notifications_by_report(user_id=10)

    assert result == {}
    notification_repository.list_unread_message_notifications.assert_called_once_with(user_id=10)


# T2 — loop 1 time, C1=False (N6 reached)
def test_count_unread_counts_single_notification_with_report_id(
    single_notification_with_report_id_case: dict[str, object],
) -> None:
    service = single_notification_with_report_id_case["service"]

    result = service.count_unread_message_notifications_by_report(user_id=10)

    assert result == {20: 1}


# T3 — loop N times, C1=True (N5) and C1=False (N6), accumulation verified
def test_count_unread_aggregates_and_skips_notifications_without_report_id(
    multiple_notifications_mixed_case: dict[str, object],
) -> None:
    service = multiple_notifications_mixed_case["service"]

    result = service.count_unread_message_notifications_by_report(user_id=10)

    assert result == {20: 2, 30: 1}