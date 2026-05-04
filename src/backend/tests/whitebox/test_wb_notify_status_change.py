from __future__ import annotations

from unittest.mock import Mock, call

import pytest

from participium.models.enums import NotificationType
from participium.models.report import Report
from participium.models.user import User
from participium.services.notification_service import NotificationService


pytestmark = pytest.mark.whitebox


def _user(*, user_id: int) -> User:
    return User(id=user_id)


def _report(*, report_id: int) -> Report:
    return Report(id=report_id)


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
    # `create_notification` is unimplemented in the service; mock it so the
    # structural tests can verify *which* recipients trigger a call.
    service.create_notification = Mock(return_value=None)
    return {
        "service": service,
        "session": session,
        "notification_repository": notification_repository,
    }


# T1 - empty recipients list -> loop 0 iterations -> create_notification never called
def test_t1_empty_recipients_does_not_call_create_notification(
    notification_service_bundle: dict[str, object],
) -> None:
    service = notification_service_bundle["service"]
    report = _report(report_id=10)

    result = service.notify_status_change(
        recipients=[], report=report, body="Status updated."
    )

    assert result is None
    service.create_notification.assert_not_called()


# T2 - single None recipient -> C1a=True (short-circuited) -> skip -> not called
def test_t2_none_recipient_is_skipped(
    notification_service_bundle: dict[str, object],
) -> None:
    service = notification_service_bundle["service"]
    report = _report(report_id=10)

    result = service.notify_status_change(
        recipients=[None], report=report, body="Status updated."
    )

    assert result is None
    service.create_notification.assert_not_called()


# T3 - one valid recipient -> C1a=False, C1b=False -> create_notification called once
def test_t3_single_valid_recipient_triggers_one_notification(
    notification_service_bundle: dict[str, object],
) -> None:
    service = notification_service_bundle["service"]
    report = _report(report_id=10)
    user = _user(user_id=1)

    result = service.notify_status_change(
        recipients=[user], report=report, body="Status updated."
    )

    assert result is None
    service.create_notification.assert_called_once_with(
        user,
        NotificationType.STATUS_CHANGE,
        "Report #10 status updated",
        "Status updated.",
        report=report,
    )


# T4 - duplicate recipient -> first iter C1=False (process), second iter C1b=True (skip)
def test_t4_duplicate_recipient_is_deduplicated(
    notification_service_bundle: dict[str, object],
) -> None:
    service = notification_service_bundle["service"]
    report = _report(report_id=10)
    user = _user(user_id=1)

    result = service.notify_status_change(
        recipients=[user, user], report=report, body="Status updated."
    )

    assert result is None
    service.create_notification.assert_called_once_with(
        user,
        NotificationType.STATUS_CHANGE,
        "Report #10 status updated",
        "Status updated.",
        report=report,
    )


# T5 - mixed list [None, u1, None, u2, u1] -> loop N iterations,
#      all C1 paths exercised, exactly two distinct notifications dispatched
def test_t5_mixed_recipients_dispatches_only_to_unique_non_null_users(
    notification_service_bundle: dict[str, object],
) -> None:
    service = notification_service_bundle["service"]
    report = _report(report_id=10)
    user_one = _user(user_id=1)
    user_two = _user(user_id=2)

    result = service.notify_status_change(
        recipients=[None, user_one, None, user_two, user_one],
        report=report,
        body="Status updated.",
    )

    assert result is None
    assert service.create_notification.call_count == 2
    service.create_notification.assert_has_calls(
        [
            call(
                user_one,
                NotificationType.STATUS_CHANGE,
                "Report #10 status updated",
                "Status updated.",
                report=report,
            ),
            call(
                user_two,
                NotificationType.STATUS_CHANGE,
                "Report #10 status updated",
                "Status updated.",
                report=report,
            ),
        ]
    )
