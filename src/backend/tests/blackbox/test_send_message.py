from __future__ import annotations

from datetime import datetime, timezone

import pytest

from participium.core.exceptions import AuthorizationError, ValidationError
from participium.models.enums import ReportStatus, Role
from participium.models.message import Message
from participium.models.report import Report, ReportStatusHistory
from participium.models.user import User
from participium.services.messaging_service import MessagingService


REPORTER = User(
    id=501,
    username="luca.bianchi",
    first_name="Luca",
    last_name="Bianchi",
    email="luca.bianchi@example.com",
    password_hash="HASHED_PASSWORD_501",
    role=Role.CITIZEN,
    is_active=True,
    is_email_verified=True,
)

OPERATOR = User(
    id=502,
    username="op.rossi",
    first_name="Marco",
    last_name="Rossi",
    email="op.rossi@example.com",
    password_hash="HASHED_PASSWORD_502",
    role=Role.OPERATOR,
    is_active=True,
    is_email_verified=True,
)

UNRELATED_CITIZEN = User(
    id=503,
    username="anna.verdi",
    first_name="Anna",
    last_name="Verdi",
    email="anna.verdi@example.com",
    password_hash="HASHED_PASSWORD_503",
    role=Role.CITIZEN,
    is_active=True,
    is_email_verified=True,
)


REPORT_WITH_PRIOR_MESSAGE = Report(
    id=601,
    title="Broken streetlight",
    description="The streetlight on Via Roma is broken.",
    latitude=45.0703,
    longitude=7.6869,
    status=ReportStatus.IN_PROGRESS,
    reporter_id=REPORTER.id,
    reporter=REPORTER,
    status_history=[
        ReportStatusHistory(
            id=701,
            report_id=601,
            previous_status=ReportStatus.PENDING_APPROVAL,
            new_status=ReportStatus.ASSIGNED,
            note="Assigned to operator.",
            changed_by_id=OPERATOR.id,
            changed_by=OPERATOR,
            created_at=datetime(2025, 1, 10, 10, 0, 0, tzinfo=timezone.utc),
        ),
    ],
)

REPORT_ONLY_STATUS_HISTORY = Report(
    id=602,
    title="Damaged bench",
    description="A park bench is broken near the entrance.",
    latitude=45.0710,
    longitude=7.6880,
    status=ReportStatus.ASSIGNED,
    reporter_id=REPORTER.id,
    reporter=REPORTER,
    status_history=[
        ReportStatusHistory(
            id=702,
            report_id=602,
            previous_status=ReportStatus.PENDING_APPROVAL,
            new_status=ReportStatus.ASSIGNED,
            note="Assigned to operator.",
            changed_by_id=OPERATOR.id,
            changed_by=OPERATOR,
            created_at=datetime(2025, 2, 5, 9, 0, 0, tzinfo=timezone.utc),
        ),
    ],
)

REPORT_NO_OPERATOR_INVOLVEMENT = Report(
    id=603,
    title="Pothole on Via Po",
    description="A large pothole near the bridge.",
    latitude=45.0703,
    longitude=7.6869,
    status=ReportStatus.PENDING_APPROVAL,
    reporter_id=REPORTER.id,
    reporter=REPORTER,
    status_history=[],
)


PRIOR_OPERATOR_MESSAGE = Message(
    id=801,
    report_id=601,
    sender_id=OPERATOR.id,
    recipient_id=REPORTER.id,
    body="We are looking into the streetlight issue.",
    sender=OPERATOR,
    recipient=REPORTER,
)


@pytest.fixture
def seed_send_message_data() -> None:
    # Populate the system with the data needed by
    # `MessagingService.send_message`.
    #
    # Suggested dataset:
    # - Users: `REPORTER`, `OPERATOR`, `UNRELATED_CITIZEN`
    # - Reports:
    #     * `REPORT_WITH_PRIOR_MESSAGE` (id=601):
    #         - status_history contains an event changed by OPERATOR
    #         - message_repository contains `PRIOR_OPERATOR_MESSAGE` for report 601
    #     * `REPORT_ONLY_STATUS_HISTORY` (id=602):
    #         - status_history contains an event changed by OPERATOR
    #         - no messages exist for report 602
    #     * `REPORT_NO_OPERATOR_INVOLVEMENT` (id=603):
    #         - empty status_history, no messages, no operator interaction
    pass


@pytest.mark.skip(reason="Disabled.")
def test_send_message_operator_to_reporter(seed_send_message_data: None) -> None:
    # Operator sends a message: recipient is the report's reporter.
    messaging_service = MessagingService()

    message = messaging_service.send_message(
        report=REPORT_WITH_PRIOR_MESSAGE,
        sender=OPERATOR,
        body="Need more details about the location.",
    )

    assert isinstance(message, Message)
    assert message.body == "Need more details about the location."
    assert message.sender_id == OPERATOR.id
    assert message.recipient_id == REPORTER.id


@pytest.mark.skip(reason="Disabled.")
def test_send_message_reporter_replies_to_prior_operator_message(
    seed_send_message_data: None,
) -> None:
    # Citizen reporter replies; an operator already sent a message in the thread,
    # so the recipient is resolved as that operator.
    messaging_service = MessagingService()

    message = messaging_service.send_message(
        report=REPORT_WITH_PRIOR_MESSAGE,
        sender=REPORTER,
        body="Thanks for looking into it.",
    )

    assert isinstance(message, Message)
    assert message.sender_id == REPORTER.id
    assert message.recipient_id == OPERATOR.id


@pytest.mark.skip(reason="Disabled.")
def test_send_message_reporter_with_only_status_history_operator(
    seed_send_message_data: None,
) -> None:
    # No previous messages, but an operator appears in status_history.
    # Recipient should be resolved from the status_history.
    messaging_service = MessagingService()

    message = messaging_service.send_message(
        report=REPORT_ONLY_STATUS_HISTORY,
        sender=REPORTER,
        body="Any update on this?",
    )

    assert isinstance(message, Message)
    assert message.sender_id == REPORTER.id
    assert message.recipient_id == OPERATOR.id


@pytest.mark.skip(reason="Disabled.")
def test_send_message_empty_body(seed_send_message_data: None) -> None:
    messaging_service = MessagingService()

    with pytest.raises(ValidationError):
        messaging_service.send_message(
            report=REPORT_WITH_PRIOR_MESSAGE,
            sender=OPERATOR,
            body="",
        )


@pytest.mark.skip(reason="Disabled.")
def test_send_message_whitespace_body(seed_send_message_data: None) -> None:
    # A body that becomes empty after trimming is still considered invalid.
    messaging_service = MessagingService()

    with pytest.raises(ValidationError):
        messaging_service.send_message(
            report=REPORT_WITH_PRIOR_MESSAGE,
            sender=OPERATOR,
            body="   ",
        )


@pytest.mark.skip(reason="Disabled.")
def test_send_message_unrelated_citizen_unauthorized(
    seed_send_message_data: None,
) -> None:
    # A citizen who is neither the reporter nor an operator should not be
    # allowed to send messages on this report's thread.
    messaging_service = MessagingService()

    with pytest.raises(AuthorizationError):
        messaging_service.send_message(
            report=REPORT_WITH_PRIOR_MESSAGE,
            sender=UNRELATED_CITIZEN,
            body="Hello there.",
        )


@pytest.mark.skip(reason="Disabled.")
def test_send_message_no_recipient_resolvable(seed_send_message_data: None) -> None:
    # The reporter sends the very first message on a report that has had no
    # operator interaction at all (no messages, no operator in status_history).
    # No recipient can be resolved -> ValidationError.
    messaging_service = MessagingService()

    with pytest.raises(ValidationError):
        messaging_service.send_message(
            report=REPORT_NO_OPERATOR_INVOLVEMENT,
            sender=REPORTER,
            body="Hello, anyone?",
        )
