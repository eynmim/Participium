from __future__ import annotations

from datetime import datetime
from unittest.mock import MagicMock

import pytest

from participium.core.serialization import (
    _media_url,
    _serialize_party,
    _serialize_reporter,
    _viewer_follows_report,
    serialize_category,
    serialize_message,
    serialize_notification,
    serialize_photo,
    serialize_report_detail,
    serialize_report_summary,
    serialize_user,
)
from participium.models.enums import NotificationType, ReportStatus, Role

pytestmark = pytest.mark.unit

_TS = datetime(2024, 1, 1, 12, 0, 0)


def _make_user(
    id=1,
    username="user1",
    first_name="Alice",
    last_name="Doe",
    email="alice@example.com",
    role=Role.CITIZEN,
    category_id=None,
    category=None,
    is_active=True,
    is_email_verified=True,
    email_notifications_enabled=True,
    profile_picture_path=None,
):
    u = MagicMock()
    u.id = id
    u.username = username
    u.first_name = first_name
    u.last_name = last_name
    u.email = email
    u.role = role
    u.category_id = category_id
    u.category = category
    u.is_active = is_active
    u.is_email_verified = is_email_verified
    u.email_notifications_enabled = email_notifications_enabled
    u.profile_picture_path = profile_picture_path
    u.created_at = _TS
    return u


def _make_category(id=10, name="Roads", is_active=True):
    c = MagicMock()
    c.id = id
    c.name = name
    c.is_active = is_active
    c.created_at = _TS
    return c


def _make_report(
    id=100,
    title="Broken road",
    description="Big hole",
    status=ReportStatus.ASSIGNED,
    is_anonymous=False,
    reporter=None,
    reporter_id=1,
    category=None,
    category_id=10,
    latitude=45.0,
    longitude=9.0,
    photos=None,
    followers=None,
    status_history=None,
    messages=None,
    rejection_reason=None,
):
    r = MagicMock()
    r.id = id
    r.title = title
    r.description = description
    r.status = status
    r.is_anonymous = is_anonymous
    r.reporter = reporter
    r.reporter_id = reporter_id
    r.category = category or _make_category()
    r.category_id = category_id
    r.latitude = latitude
    r.longitude = longitude
    r.photos = photos or []
    r.followers = followers or []
    r.status_history = status_history or []
    r.messages = messages or []
    r.rejection_reason = rejection_reason
    r.created_at = _TS
    r.updated_at = _TS
    return r


def _make_notification(
    id=50,
    ntype=NotificationType.STATUS_CHANGE,
    title="Update",
    body="Report updated",
    report_id=100,
    is_read=False,
):
    n = MagicMock()
    n.id = id
    n.type = ntype
    n.title = title
    n.body = body
    n.report_id = report_id
    n.is_read = is_read
    n.created_at = _TS
    return n


def _make_message(id=200, report_id=100, body="Hello", sender=None, recipient=None):
    m = MagicMock()
    m.id = id
    m.report_id = report_id
    m.body = body
    m.sender = sender
    m.recipient = recipient
    m.created_at = _TS
    return m


def _make_photo(id=300, file_path="img.jpg", original_filename="img.jpg", content_type="image/jpeg"):
    p = MagicMock()
    p.id = id
    p.file_path = file_path
    p.original_filename = original_filename
    p.content_type = content_type
    return p


class TestMediaUrl:
    def test_none_returns_none(self):
        assert _media_url(None) is None

    def test_empty_returns_none(self):
        assert _media_url("") is None

    def test_path_prefixed(self):
        assert _media_url("photo.jpg") == "/static/uploads/photo.jpg"


class TestSerializeCategory:
    def test_fields_present(self):
        cat = _make_category()
        dto = serialize_category(cat)
        assert dto["id"] == 10
        assert dto["name"] == "Roads"
        assert dto["is_active"] is True
        assert dto["created_at"] == _TS.isoformat()


class TestSerializeUser:
    def test_basic_fields(self):
        user = _make_user()
        dto = serialize_user(user)
        assert dto["id"] == 1
        assert dto["username"] == "user1"
        assert dto["email"] == "alice@example.com"
        assert dto["role"] == "citizen"
        assert dto["is_active"] is True
        assert dto["profile_picture_url"] is None

    def test_with_profile_picture(self):
        user = _make_user(profile_picture_path="pic.jpg")
        dto = serialize_user(user)
        assert dto["profile_picture_url"] == "/static/uploads/pic.jpg"

    def test_with_category(self):
        cat = _make_category()
        user = _make_user(category_id=10, category=cat)
        dto = serialize_user(user)
        assert dto["category"] is not None
        assert dto["category"]["name"] == "Roads"

    def test_without_category(self):
        user = _make_user(category=None)
        dto = serialize_user(user)
        assert dto["category"] is None


class TestSerializeNotification:
    def test_fields_present(self):
        n = _make_notification()
        dto = serialize_notification(n)
        assert dto["id"] == 50
        assert dto["type"] == "status_change"
        assert dto["title"] == "Update"
        assert dto["is_read"] is False
        assert dto["report_id"] == 100


class TestSerializePhoto:
    def test_fields_present(self):
        photo = _make_photo()
        dto = serialize_photo(photo)
        assert dto["id"] == 300
        assert dto["file_path"] == "img.jpg"
        assert dto["url"] == "/static/uploads/img.jpg"
        assert dto["original_filename"] == "img.jpg"
        assert dto["content_type"] == "image/jpeg"


class TestSerializeParty:
    def test_none_user_is_deleted(self):
        dto = _serialize_party(None)
        assert dto["id"] is None
        assert dto["display_name"] == "Deleted User"
        assert dto["role"] is None

    def test_user_with_full_name(self):
        user = _make_user(first_name="Alice", last_name="Doe")
        dto = _serialize_party(user)
        assert dto["display_name"] == "Alice Doe"
        assert dto["id"] == 1

    def test_user_with_no_name_falls_back_to_username(self):
        user = _make_user(first_name="", last_name="")
        dto = _serialize_party(user)
        assert dto["display_name"] == "user1"


class TestSerializeReporter:
    def test_deleted_reporter(self):
        report = _make_report(reporter=None, reporter_id=None)
        dto = _serialize_reporter(report, viewer=None)
        assert dto["display_name"] == "Deleted Citizen"
        assert dto["id"] is None

    def test_non_anonymous_returns_party(self):
        reporter = _make_user()
        report = _make_report(is_anonymous=False, reporter=reporter, reporter_id=reporter.id)
        dto = _serialize_reporter(report, viewer=None)
        assert dto["id"] == 1

    def test_anonymous_no_viewer(self):
        reporter = _make_user()
        report = _make_report(is_anonymous=True, reporter=reporter, reporter_id=reporter.id)
        dto = _serialize_reporter(report, viewer=None)
        assert dto["display_name"] == "Anonymous Citizen"
        assert dto["id"] is None

    def test_anonymous_admin_viewer_sees_real_reporter(self):
        reporter = _make_user(id=1)
        admin = _make_user(id=99, role=Role.ADMIN)
        report = _make_report(is_anonymous=True, reporter=reporter, reporter_id=1)
        dto = _serialize_reporter(report, viewer=admin)
        assert dto["id"] == 1

    def test_anonymous_operator_same_category_sees_reporter(self):
        reporter = _make_user(id=1)
        operator = _make_user(id=2, role=Role.OPERATOR, category_id=10)
        report = _make_report(is_anonymous=True, reporter=reporter, reporter_id=1, category_id=10)
        dto = _serialize_reporter(report, viewer=operator)
        assert dto["id"] == 1

    def test_anonymous_operator_different_category_hidden(self):
        reporter = _make_user(id=1)
        operator = _make_user(id=2, role=Role.OPERATOR, category_id=99)
        report = _make_report(is_anonymous=True, reporter=reporter, reporter_id=1, category_id=10)
        dto = _serialize_reporter(report, viewer=operator)
        assert dto["display_name"] == "Anonymous Citizen"

    def test_anonymous_reporter_sees_own_data(self):
        reporter = _make_user(id=1)
        report = _make_report(is_anonymous=True, reporter=reporter, reporter_id=1)
        dto = _serialize_reporter(report, viewer=reporter)
        assert dto["id"] == 1

    def test_anonymous_other_citizen_hidden(self):
        reporter = _make_user(id=1)
        viewer = _make_user(id=2, role=Role.CITIZEN)
        report = _make_report(is_anonymous=True, reporter=reporter, reporter_id=1)
        dto = _serialize_reporter(report, viewer=viewer)
        assert dto["display_name"] == "Anonymous Citizen"


class TestViewerFollowsReport:
    def test_none_viewer_returns_false(self):
        report = _make_report()
        assert _viewer_follows_report(report, None) is False

    def test_viewer_not_in_followers_returns_false(self):
        user = _make_user(id=1)
        follower = MagicMock()
        follower.user_id = 99
        report = _make_report(followers=[follower])
        assert _viewer_follows_report(report, user) is False

    def test_viewer_in_followers_returns_true(self):
        user = _make_user(id=1)
        follower = MagicMock()
        follower.user_id = 1
        report = _make_report(followers=[follower])
        assert _viewer_follows_report(report, user) is True


class TestSerializeMessage:
    def test_fields_present(self):
        sender = _make_user(id=1)
        recipient = _make_user(id=2)
        msg = _make_message(sender=sender, recipient=recipient)
        dto = serialize_message(msg)
        assert dto["id"] == 200
        assert dto["body"] == "Hello"
        assert dto["sender"]["id"] == 1
        assert dto["recipient"]["id"] == 2


class TestSerializeReportSummary:
    def test_basic_fields(self):
        report = _make_report()
        dto = serialize_report_summary(report)
        assert dto["id"] == 100
        assert dto["title"] == "Broken road"
        assert dto["status"] == "Assigned"
        assert dto["followers_count"] == 0
        assert dto["is_followed_by_current_user"] is False
        assert dto["is_public"] is True

    def test_pending_report_is_not_public(self):
        report = _make_report(status=ReportStatus.PENDING_APPROVAL)
        dto = serialize_report_summary(report)
        assert dto["is_public"] is False


class TestSerializeReportDetail:
    def test_includes_status_history(self):
        report = _make_report(status_history=[])
        dto = serialize_report_detail(report)
        assert "status_history" in dto

    def test_messages_excluded_by_default(self):
        report = _make_report()
        dto = serialize_report_detail(report)
        assert "messages" not in dto

    def test_messages_included_when_requested(self):
        sender = _make_user(id=1)
        recipient = _make_user(id=2)
        msg = _make_message(sender=sender, recipient=recipient)
        msg.created_at = _TS
        report = _make_report(messages=[msg])
        dto = serialize_report_detail(report, include_messages=True)
        assert "messages" in dto
        assert len(dto["messages"]) == 1

    def test_can_access_messages_flag(self):
        report = _make_report()
        dto = serialize_report_detail(report, include_messages=True)
        assert dto["can_access_messages"] is True

    def test_status_history_sorted_by_created_at(self):
        h1 = MagicMock()
        h1.id = 1
        h1.previous_status = None
        h1.new_status = ReportStatus.PENDING_APPROVAL
        h1.note = None
        h1.changed_by = None
        h1.created_at = datetime(2024, 1, 2)

        h2 = MagicMock()
        h2.id = 2
        h2.previous_status = ReportStatus.PENDING_APPROVAL
        h2.new_status = ReportStatus.ASSIGNED
        h2.note = None
        h2.changed_by = None
        h2.created_at = datetime(2024, 1, 1)

        report = _make_report(status_history=[h1, h2])
        dto = serialize_report_detail(report)
        assert dto["status_history"][0]["new_status"] == "Assigned"
