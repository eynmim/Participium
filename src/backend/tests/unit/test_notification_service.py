from __future__ import annotations

from unittest.mock import Mock

import pytest

from participium.core.exceptions import AuthorizationError, NotFoundError
from participium.models.enums import NotificationType
from participium.services.notification_service import NotificationService

pytestmark = pytest.mark.unit


@pytest.fixture
def bundle():
    session = Mock()
    notif_repo = Mock()
    email_gw = Mock()

    service = NotificationService(
        session=session,
        notification_repository=notif_repo,
        email_gateway=email_gw,
    )

    return {
        "service": service,
        "session": session,
        "notif_repo": notif_repo,
        "email_gw": email_gw,
    }


def _make_user(id=1, email_notifications_enabled=True, email="u@example.com"):
    u = Mock()
    u.id = id
    u.email = email
    u.email_notifications_enabled = email_notifications_enabled
    return u


def _make_report(id=10):
    r = Mock()
    r.id = id
    return r


def test_none_user_returns_none(bundle):
    result = bundle["service"].create_notification(
        None,
        NotificationType.STATUS_CHANGE,
        "T",
        "B",
    )

    assert result is None
    bundle["notif_repo"].add.assert_not_called()


def test_creates_notification_for_user(bundle):
    user = _make_user()

    result = bundle["service"].create_notification(
        user,
        NotificationType.STATUS_CHANGE,
        "Title",
        "Body",
    )

    bundle["notif_repo"].add.assert_called_once()
    assert result is not None


def test_sends_email_when_enabled(bundle):
    user = _make_user(email_notifications_enabled=True)

    bundle["service"].create_notification(
        user,
        NotificationType.MESSAGE,
        "T",
        "B",
    )

    bundle["email_gw"].send.assert_called_once_with(user.email, "T", "B")


def test_no_email_when_disabled(bundle):
    user = _make_user(email_notifications_enabled=False)

    bundle["service"].create_notification(
        user,
        NotificationType.MESSAGE,
        "T",
        "B",
    )

    bundle["email_gw"].send.assert_not_called()


def test_email_failure_is_swallowed(bundle):
    user = _make_user(email_notifications_enabled=True)

    bundle["email_gw"].send.side_effect = Exception("SMTP down")

    result = bundle["service"].create_notification(
        user,
        NotificationType.MESSAGE,
        "T",
        "B",
    )

    assert result is not None


def test_notification_linked_to_report(bundle):
    user = _make_user()
    report = _make_report()

    bundle["service"].create_notification(
        user,
        NotificationType.STATUS_CHANGE,
        "T",
        "B",
        report=report,
    )

    notif = bundle["notif_repo"].add.call_args[0][0]

    assert notif.report_id == report.id


# notify status change

def test_deduplicates_recipients(bundle):
    user = _make_user(id=1)
    report = _make_report()

    bundle["service"].notify_status_change([user, user], report, "body")

    bundle["notif_repo"].add.assert_called_once()


def test_skips_none_recipients(bundle):
    report = _make_report()

    bundle["service"].notify_status_change([None, None], report, "body")

    bundle["notif_repo"].add.assert_not_called()


def test_notifies_multiple_distinct_users(bundle):
    u1 = _make_user(id=1)
    u2 = _make_user(id=2)
    report = _make_report()

    bundle["service"].notify_status_change([u1, u2], report, "body")

    assert bundle["notif_repo"].add.call_count == 2


# notify new message

def test_creates_message_notification(bundle):
    user = _make_user()
    report = _make_report()

    bundle["service"].notify_new_message(
        user,
        report,
        "Alice",
        "hello",
    )

    bundle["notif_repo"].add.assert_called_once()

    notif = bundle["notif_repo"].add.call_args[0][0]

    assert notif.type == NotificationType.MESSAGE


def test_none_recipient_does_nothing(bundle):
    report = _make_report()

    bundle["service"].notify_new_message(
        None,
        report,
        "Alice",
        "hello",
    )

    bundle["notif_repo"].add.assert_not_called()


# count unread message notifications by report

def test_empty_list_returns_empty_dict(bundle):
    bundle["notif_repo"].list_unread_message_notifications.return_value = []

    result = bundle["service"].count_unread_message_notifications_by_report(user_id=1)

    assert result == {}


def test_counts_per_report(bundle):
    n1 = Mock()
    n1.report_id = 10

    n2 = Mock()
    n2.report_id = 10

    n3 = Mock()
    n3.report_id = 20

    bundle["notif_repo"].list_unread_message_notifications.return_value = [n1, n2, n3]

    result = bundle["service"].count_unread_message_notifications_by_report(user_id=1)

    assert result == {10: 2, 20: 1}


def test_skips_notifications_with_no_report(bundle):
    n = Mock()
    n.report_id = None

    bundle["notif_repo"].list_unread_message_notifications.return_value = [n]

    result = bundle["service"].count_unread_message_notifications_by_report(user_id=1)

    assert result == {}


# mark report message notifications as read

def test_marks_notifications_as_read(bundle):
    n1 = Mock()
    n2 = Mock()

    n1.is_read = False
    n2.is_read = False

    bundle["notif_repo"].list_unread_message_notifications.return_value = [n1, n2]

    count = bundle["service"].mark_report_message_notifications_as_read(1, 10)

    assert count == 2
    assert n1.is_read is True
    assert n2.is_read is True

    bundle["session"].commit.assert_called_once()


def test_empty_list_no_commit(bundle):
    bundle["notif_repo"].list_unread_message_notifications.return_value = []

    count = bundle["service"].mark_report_message_notifications_as_read(1, 10)

    assert count == 0
    bundle["session"].commit.assert_not_called()


# get user notification

def test_not_found_raises(bundle):
    bundle["notif_repo"].get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        bundle["service"].get_user_notification(1, 99)


def test_wrong_user_raises(bundle):
    n = Mock()
    n.user_id = 99

    bundle["notif_repo"].get_by_id.return_value = n

    with pytest.raises(AuthorizationError):
        bundle["service"].get_user_notification(
            user_id=1,
            notification_id=50,
        )


def test_correct_user_returns_notification(bundle):
    n = Mock()
    n.user_id = 1

    bundle["notif_repo"].get_by_id.return_value = n

    result = bundle["service"].get_user_notification(1, 50)

    assert result is n


# mark as read

def test_sets_is_read_true(bundle):
    n = Mock()
    n.is_read = False

    result = bundle["service"].mark_as_read(n)

    assert result.is_read is True
    bundle["session"].commit.assert_called_once()
