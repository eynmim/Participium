from __future__ import annotations

import pytest
from unittest.mock import Mock

from participium.core.exceptions import AuthorizationError, NotFoundError
from participium.models.enums import NotificationType
from tests.integration.conftest import make_category, make_user


from participium.repositories.notification_repository import NotificationRepository
from participium.services.notification_service import NotificationService
pytestmark = pytest.mark.integration


@pytest.fixture
def email_gateway():
    return Mock()


@pytest.fixture
def notification_repo(db_session):
    return NotificationRepository(db_session)


@pytest.fixture
def notification_service(db_session, notification_repo, email_gateway):
    return NotificationService(
        session=db_session,
        notification_repository=notification_repo,
        email_gateway=email_gateway,
    )


def _make_report(session, reporter, category):
    from participium.models.enums import ReportStatus
    from participium.models.report import Report
    report = Report(
        title="Test", description="Desc", latitude=45.0, longitude=9.0,
        is_anonymous=False, status=ReportStatus.ASSIGNED,
        reporter_id=reporter.id, category_id=category.id,
    )
    session.add(report)
    session.commit()
    return report


#create notification
def test_creates_for_user(notification_service, db_session, notification_repo):
    cat = make_category(db_session)
    user = make_user(db_session, username="notif_u", email="nu@e.com")
    notif = notification_service.create_notification(
        user, NotificationType.STATUS_CHANGE, "Title", "Body"
    )
    assert notif is not None
    assert notif.user_id == user.id

def test_none_user_returns_none(notification_service):
    result = notification_service.create_notification(
        None, NotificationType.STATUS_CHANGE, "T", "B"
    )
    assert result is None

def test_email_sent_when_enabled(notification_service, db_session, email_gateway):
    user = make_user(db_session, username="email_u", email="eu@e.com")
    notification_service.create_notification(user, NotificationType.MESSAGE, "T", "B")
    email_gateway.send.assert_called_once()


#list notifications
def test_lists_user_notifications(notification_service, db_session):
    user = make_user(db_session, username="list_u", email="lu@e.com")
    notification_service.create_notification(user, NotificationType.STATUS_CHANGE, "T1", "B1")
    notification_service.create_notification(user, NotificationType.MESSAGE, "T2", "B2")
    db_session.flush()
    results = notification_service.list_notifications(user.id)
    assert len(results) == 2

def test_does_not_return_other_users_notifications(notification_service, db_session):
    u1 = make_user(db_session, username="nu1", email="nu1@e.com")
    u2 = make_user(db_session, username="nu2", email="nu2@e.com")
    notification_service.create_notification(u1, NotificationType.MESSAGE, "T", "B")
    db_session.flush()
    results = notification_service.list_notifications(u2.id)
    assert len(results) == 0


#mark as read:
def test_marks_notification_read(notification_service, db_session):
    user = make_user(db_session, username="read_u", email="ru@e.com")
    notif = notification_service.create_notification(
        user, NotificationType.STATUS_CHANGE, "T", "B"
    )
    db_session.flush()
    assert notif.is_read is False
    result = notification_service.mark_as_read(notif)
    assert result.is_read is True


#get user notification
def test_returns_own_notification(notification_service, db_session):
    user = make_user(db_session, username="own_u", email="own@e.com")
    notif = notification_service.create_notification(user, NotificationType.MESSAGE, "T", "B")
    db_session.flush()
    result = notification_service.get_user_notification(user.id, notif.id)
    assert result.id == notif.id

def test_other_user_raises_authorization(notification_service, db_session):
    u1 = make_user(db_session, username="gu1", email="gu1@e.com")
    u2 = make_user(db_session, username="gu2", email="gu2@e.com")
    notif = notification_service.create_notification(u1, NotificationType.MESSAGE, "T", "B")
    db_session.flush()
    with pytest.raises(AuthorizationError):
        notification_service.get_user_notification(u2.id, notif.id)

def test_missing_notification_raises(notification_service, db_session):
    user = make_user(db_session, username="miss_u", email="mu@e.com")
    with pytest.raises(NotFoundError):
        notification_service.get_user_notification(user.id, 9999)

#notification repository delete for user
def test_removes_all_user_notifications(notification_service, notification_repo, db_session):
    user = make_user(db_session, username="del_notif_u", email="delnu@e.com")
    notification_service.create_notification(user, NotificationType.STATUS_CHANGE, "T1", "B1")
    notification_service.create_notification(user, NotificationType.MESSAGE, "T2", "B2")
    db_session.flush()
    assert len(notification_repo.list_for_user(user.id)) == 2
    notification_repo.delete_for_user(user.id)
    db_session.flush()
    assert len(notification_repo.list_for_user(user.id)) == 0

def test_does_not_delete_other_users_notifications(notification_service, notification_repo, db_session):
    u1 = make_user(db_session, username="del_u1", email="delu1@e.com")
    u2 = make_user(db_session, username="del_u2", email="delu2@e.com")
    notification_service.create_notification(u1, NotificationType.MESSAGE, "T", "B")
    notification_service.create_notification(u2, NotificationType.MESSAGE, "T", "B")
    db_session.flush()
    notification_repo.delete_for_user(u1.id)
    db_session.flush()
    assert len(notification_repo.list_for_user(u2.id)) == 1


#count unread message notifications
def test_counts_per_report(notification_service, db_session):
    cat = make_category(db_session, "Count Cat")
    user = make_user(db_session, username="count_u", email="cu@e.com")
    reporter = make_user(db_session, username="reporter_u", email="rep@e.com")
    report = _make_report(db_session, reporter, cat)

    notification_service.create_notification(
        user, NotificationType.MESSAGE, "T", "B", report=report
    )
    notification_service.create_notification(
        user, NotificationType.MESSAGE, "T2", "B2", report=report
    )
    db_session.flush()
    counts = notification_service.count_unread_message_notifications_by_report(user.id)
    assert counts.get(report.id, 0) == 2

def test_mark_report_notifications_read(notification_service, db_session):
    cat = make_category(db_session, "Read Cat")
    user = make_user(db_session, username="mread_u", email="mru@e.com")
    reporter = make_user(db_session, username="mread_rep", email="mrep@e.com")
    report = _make_report(db_session, reporter, cat)

    notification_service.create_notification(
        user, NotificationType.MESSAGE, "T", "B", report=report
    )
    db_session.flush()
    count = notification_service.mark_report_message_notifications_as_read(user.id, report.id)
    assert count == 1
    updated_counts = notification_service.count_unread_message_notifications_by_report(user.id)
    assert updated_counts.get(report.id, 0) == 0
