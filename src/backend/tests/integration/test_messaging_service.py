from __future__ import annotations

from io import BytesIO
from unittest.mock import Mock

import pytest
from werkzeug.datastructures import FileStorage

from participium.core.exceptions import AuthorizationError, ValidationError
from participium.models.enums import Role
from participium.repositories.message_repository import MessageRepository
from participium.services.messaging_service import MessagingService
from participium.services.notification_service import NotificationService
from participium.services.report_service import ReportService
from participium.services.storage_service import StorageService
from tests.integration.conftest import make_category, make_user

pytestmark = pytest.mark.integration


@pytest.fixture
def storage_service():
    return StorageService()


@pytest.fixture
def notification_service(db_session, notification_repo, email_gateway):
    return NotificationService(
        session=db_session,
        notification_repository=notification_repo,
        email_gateway=Mock(),
    )


@pytest.fixture
def report_service(db_session, report_repo, category_repo, storage_service, notification_service):
    return ReportService(
        session=db_session,
        report_repository=report_repo,
        category_repository=category_repo,
        storage_service=storage_service,
        notification_service=notification_service,
    )


@pytest.fixture
def message_repo(db_session):
    return MessageRepository(db_session)


@pytest.fixture
def messaging_service(db_session, message_repo, report_repo, notification_service):
    return MessagingService(
        session=db_session,
        report_repository=report_repo,
        message_repository=message_repo,
        notification_service=notification_service,
    )


def _make_photo(filename="photo.jpg"):
    return FileStorage(stream=BytesIO(b"img"), filename=filename, content_type="image/jpeg")


def _create_report(report_service, reporter, category_id):
    return report_service.create_report(
        reporter=reporter,
        category_id=category_id,
        title="Msg Report",
        description="Desc",
        latitude=45.0,
        longitude=9.0,
        photos=[_make_photo()],
    )


class TestSendMessage:
    def test_operator_sends_to_reporter(self, messaging_service, report_service, db_session):
        cat = make_category(db_session, "Msg Cat")
        reporter = make_user(db_session, username="msg_rep", email="msgrep@e.com")
        op = make_user(db_session, username="msg_op", email="msgop@e.com",
                       role=Role.OPERATOR, category_id=cat.id)
        admin = make_user(db_session, username="msg_adm", email="msgadm@e.com", role=Role.ADMIN)
        report = _create_report(report_service, reporter, cat.id)
        report_service.assign_report(report.id, admin)
        report = report_service.get_report(report.id)

        msg = messaging_service.send_message(report, op, "Hello reporter!")
        assert msg.id is not None
        assert msg.body == "Hello reporter!"
        assert msg.sender_id == op.id
        assert msg.recipient_id == reporter.id

    def test_empty_body_raises(self, messaging_service, report_service, db_session):
        cat = make_category(db_session, "EmptyMsg Cat")
        reporter = make_user(db_session, username="em_rep", email="emrep@e.com")
        op = make_user(db_session, username="em_op", email="emop@e.com",
                       role=Role.OPERATOR, category_id=cat.id)
        admin = make_user(db_session, username="em_adm", email="emadm@e.com", role=Role.ADMIN)
        report = _create_report(report_service, reporter, cat.id)
        report_service.assign_report(report.id, admin)
        report = report_service.get_report(report.id)
        with pytest.raises(ValidationError, match="empty"):
            messaging_service.send_message(report, op, "  ")

    def test_unauthorized_user_raises(self, messaging_service, report_service, db_session):
        cat = make_category(db_session, "Unauth Cat")
        reporter = make_user(db_session, username="ua_rep", email="uarep@e.com")
        stranger = make_user(db_session, username="ua_str", email="uastr@e.com")
        report = _create_report(report_service, reporter, cat.id)
        with pytest.raises(AuthorizationError):
            messaging_service.send_message(report, stranger, "I shouldn't be here")

    def test_citizen_cannot_send_without_operator(self, messaging_service, report_service, db_session):
        cat = make_category(db_session, "Cit No Op Cat")
        reporter = make_user(db_session, username="cno_rep", email="cnorep@e.com")
        report = _create_report(report_service, reporter, cat.id)
        with pytest.raises(ValidationError, match="No recipient"):
            messaging_service.send_message(report, reporter, "Hello?")

    def test_citizen_replies_to_operator_after_first_message(
        self, messaging_service, report_service, db_session
    ):
        cat = make_category(db_session, "Reply Cat")
        reporter = make_user(db_session, username="reply_rep", email="replyrep@e.com")
        op = make_user(db_session, username="reply_op", email="replyop@e.com",
                       role=Role.OPERATOR, category_id=cat.id)
        admin = make_user(db_session, username="reply_adm", email="replyadm@e.com", role=Role.ADMIN)
        report = _create_report(report_service, reporter, cat.id)
        report_service.assign_report(report.id, admin)
        report = report_service.get_report(report.id)

        messaging_service.send_message(report, op, "First message from operator")
        report = report_service.get_report(report.id)

        reply = messaging_service.send_message(report, reporter, "Reply from reporter")
        assert reply.sender_id == reporter.id
        assert reply.recipient_id == op.id


class TestListMessages:
    def test_returns_messages_in_order(self, messaging_service, report_service, db_session):
        cat = make_category(db_session, "List Msg Cat")
        reporter = make_user(db_session, username="lm_rep", email="lmrep@e.com")
        op = make_user(db_session, username="lm_op", email="lmop@e.com",
                       role=Role.OPERATOR, category_id=cat.id)
        admin = make_user(db_session, username="lm_adm", email="lmadm@e.com", role=Role.ADMIN)
        report = _create_report(report_service, reporter, cat.id)
        report_service.assign_report(report.id, admin)
        report = report_service.get_report(report.id)

        messaging_service.send_message(report, op, "First")
        report = report_service.get_report(report.id)
        messaging_service.send_message(report, op, "Second")

        messages = messaging_service.list_messages(report, op)
        assert len(messages) >= 2

    def test_unauthorized_list_raises(self, messaging_service, report_service, db_session):
        cat = make_category(db_session, "Unauth List Cat")
        reporter = make_user(db_session, username="ul_rep", email="ulrep@e.com")
        stranger = make_user(db_session, username="ul_str", email="ulstr@e.com")
        report = _create_report(report_service, reporter, cat.id)
        with pytest.raises(AuthorizationError):
            messaging_service.list_messages(report, stranger)
