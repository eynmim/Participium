from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from participium.core.exceptions import AuthorizationError, ValidationError
from participium.models.enums import Role
from participium.services.messaging_service import MessagingService

pytestmark = pytest.mark.unit


def _make_user(id=1, role=Role.CITIZEN, category_id=None):
    u = MagicMock()
    u.id = id
    u.role = role
    u.category_id = category_id
    u.first_name = "Alice"
    u.last_name = "Doe"
    u.username = "alice"
    return u


def _make_report(id=10, reporter_id=1, category_id=5, status_history=None, reporter=None):
    r = MagicMock()
    r.id = id
    r.reporter_id = reporter_id
    r.reporter = reporter
    r.category_id = category_id
    r.status_history = status_history or []
    return r


@pytest.fixture
def bundle():
    session = MagicMock()
    report_repo = MagicMock()
    message_repo = MagicMock()
    notif_svc = MagicMock()
    service = MessagingService(
        session=session,
        report_repository=report_repo,
        message_repository=message_repo,
        notification_service=notif_svc,
    )
    return {
        "service": service,
        "session": session,
        "message_repo": message_repo,
        "notif_svc": notif_svc,
    }


class TestCanAccessThread:
    def test_none_user_returns_false(self, bundle):
        report = _make_report()
        assert bundle["service"].can_access_thread(report, None) is False

    def test_admin_returns_true(self, bundle):
        report = _make_report()
        admin = _make_user(role=Role.ADMIN)
        assert bundle["service"].can_access_thread(report, admin) is True

    def test_operator_same_category_returns_true(self, bundle):
        report = _make_report(category_id=5)
        op = _make_user(role=Role.OPERATOR, category_id=5)
        assert bundle["service"].can_access_thread(report, op) is True

    def test_operator_different_category_returns_false(self, bundle):
        report = _make_report(reporter_id=1, category_id=5)
        op = _make_user(id=2, role=Role.OPERATOR, category_id=99)
        assert bundle["service"].can_access_thread(report, op) is False

    def test_reporter_returns_true(self, bundle):
        report = _make_report(reporter_id=1)
        citizen = _make_user(id=1, role=Role.CITIZEN)
        assert bundle["service"].can_access_thread(report, citizen) is True

    def test_other_citizen_returns_false(self, bundle):
        report = _make_report(reporter_id=1)
        citizen = _make_user(id=2, role=Role.CITIZEN)
        assert bundle["service"].can_access_thread(report, citizen) is False


class TestSendMessage:
    def test_unauthorized_user_raises(self, bundle):
        report = _make_report(reporter_id=1)
        citizen = _make_user(id=2, role=Role.CITIZEN)
        with pytest.raises(AuthorizationError):
            bundle["service"].send_message(report, citizen, "hi")

    def test_empty_body_raises(self, bundle):
        reporter = _make_user(id=1, role=Role.CITIZEN)
        operator = _make_user(id=2, role=Role.OPERATOR, category_id=5)
        report = _make_report(reporter_id=1, category_id=5)
        report.reporter = reporter
        with pytest.raises(ValidationError, match="empty"):
            bundle["service"].send_message(report, operator, "   ")

    def test_operator_sends_to_reporter(self, bundle):
        reporter = _make_user(id=1, role=Role.CITIZEN)
        operator = _make_user(id=2, role=Role.OPERATOR, category_id=5)
        report = _make_report(reporter_id=1, category_id=5)
        report.reporter = reporter
        bundle["message_repo"].add.return_value = None
        msg = bundle["service"].send_message(report, operator, "Hello citizen")
        bundle["message_repo"].add.assert_called_once()
        bundle["session"].commit.assert_called_once()

    def test_citizen_no_operator_raises_no_recipient(self, bundle):
        reporter = _make_user(id=1, role=Role.CITIZEN)
        report = _make_report(reporter_id=1)
        report.status_history = []
        bundle["message_repo"].list_for_report.return_value = []
        with pytest.raises(ValidationError, match="No recipient"):
            bundle["service"].send_message(report, reporter, "any message")


class TestResolveRecipient:
    def test_operator_gets_reporter(self, bundle):
        reporter = _make_user(id=1, role=Role.CITIZEN)
        report = _make_report(reporter=reporter)
        report.reporter = reporter
        op = _make_user(role=Role.OPERATOR, category_id=5)
        result = bundle["service"]._resolve_recipient(report, op)
        assert result is reporter

    def test_citizen_gets_operator_from_last_message(self, bundle):
        op = _make_user(id=2, role=Role.OPERATOR)
        msg = MagicMock()
        msg.sender = op
        msg.sender.role = Role.OPERATOR
        bundle["message_repo"].list_for_report.return_value = [msg]
        reporter = _make_user(id=1, role=Role.CITIZEN)
        report = _make_report(reporter_id=1)
        result = bundle["service"]._resolve_recipient(report, reporter)
        assert result is op

    def test_citizen_gets_operator_from_status_history(self, bundle):
        op = _make_user(id=2, role=Role.OPERATOR)
        bundle["message_repo"].list_for_report.return_value = []
        status_entry = MagicMock()
        status_entry.changed_by = op
        status_entry.changed_by.role = Role.OPERATOR
        report = _make_report(reporter_id=1, status_history=[status_entry])
        reporter = _make_user(id=1, role=Role.CITIZEN)
        result = bundle["service"]._resolve_recipient(report, reporter)
        assert result is op

    def test_citizen_no_operator_returns_none(self, bundle):
        bundle["message_repo"].list_for_report.return_value = []
        report = _make_report(reporter_id=1, status_history=[])
        reporter = _make_user(id=1, role=Role.CITIZEN)
        result = bundle["service"]._resolve_recipient(report, reporter)
        assert result is None


class TestSenderName:
    def test_full_name_used(self, bundle):
        user = _make_user()
        user.first_name = "Alice"
        user.last_name = "Doe"
        user.username = "alice"
        assert bundle["service"]._sender_name(user) == "Alice Doe"

    def test_empty_name_falls_back_to_username(self, bundle):
        user = _make_user()
        user.first_name = ""
        user.last_name = ""
        user.username = "alice_handle"
        assert bundle["service"]._sender_name(user) == "alice_handle"
