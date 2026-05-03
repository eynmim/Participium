from __future__ import annotations

from unittest.mock import Mock

import pytest

from participium.models.enums import Role
from participium.models.message import Message
from participium.models.report import Report, ReportStatusHistory
from participium.models.user import User
from participium.services.messaging_service import MessagingService

pytestmark = pytest.mark.whitebox

def _user(*, user_id: int, role: Role) -> User:
    return User(id=user_id, role=role)

def _message(*, message_id: int, sender: User | None) -> Message:
    return Message(id=message_id, sender=sender)

def _status_event(*, event_id: int, changed_by: User | None) -> ReportStatusHistory:
    return ReportStatusHistory(id=event_id, changed_by=changed_by)

def _report(
    *,
    report_id: int,
    reporter: User,
    status_history: list[ReportStatusHistory] | None = None,
) -> Report:
    return Report(id=report_id, reporter=reporter, status_history=status_history or [])

@pytest.fixture
def messaging_service_bundle() -> dict[str, object]:
    message_repository = Mock()
    service = MessagingService(message_repository=message_repository)
    return {"service": service, "message_repository": message_repository}


# T1 — sender is ADMIN → return reporter
def test_t1_admin_sender_returns_reporter(
    messaging_service_bundle: dict[str, object],
) -> None:
    service = messaging_service_bundle["service"]
    message_repository = messaging_service_bundle["message_repository"]
    reporter = _user(user_id=1, role=Role.CITIZEN)
    sender = _user(user_id=2, role=Role.ADMIN)
    report = _report(report_id=10, reporter=reporter)

    result = service._resolve_recipient(report=report, sender=sender)

    assert result is reporter
    message_repository.list_for_report.assert_not_called()


# T2 — sender not valid → fetch messages → first message has valid sender → return message.sender
# here "valid" means in {ADMIN, OPERATOR} for example CITIZEN, OTHER are not valid categories
def test_t2_valid_message_sender_is_returned(
    messaging_service_bundle: dict[str, object],
) -> None:
    service = messaging_service_bundle["service"]
    message_repository = messaging_service_bundle["message_repository"]
    reporter = _user(user_id=1, role=Role.CITIZEN)
    sender = _user(user_id=2, role=Role.CITIZEN)
    admin = _user(user_id=3, role=Role.ADMIN)
    report = _report(report_id=10, reporter=reporter)
    message_repository.list_for_report.return_value = [_message(message_id=101, sender=admin)]

    result = service._resolve_recipient(report=report, sender=sender)

    assert result is admin
    message_repository.list_for_report.assert_called_once_with(report.id)


# T3 — sender not valid → message has sender but role is USER/CITIZEN → loop back →
#        no more messages → first event has valid changed_by → return event.changed_by
def test_t3_invalid_message_sender_falls_back_to_status_event(
    messaging_service_bundle: dict[str, object],
) -> None:
    service = messaging_service_bundle["service"]
    message_repository = messaging_service_bundle["message_repository"]
    reporter = _user(user_id=1, role=Role.CITIZEN)
    sender = _user(user_id=2, role=Role.CITIZEN)
    citizen = _user(user_id=3, role=Role.CITIZEN)
    admin = _user(user_id=4, role=Role.ADMIN)
    status_event = _status_event(event_id=201, changed_by=admin)
    report = _report(report_id=10, reporter=reporter, status_history=[status_event])
    message_repository.list_for_report.return_value = [_message(message_id=101, sender=citizen)]

    result = service._resolve_recipient(report=report, sender=sender)

    assert result is admin


# T4 — sender not valid → no messages → event has changed_by but role is USER/CITIZEN →
#        loop back → no more events → return None
def test_t4_no_messages_invalid_event_returns_none(
    messaging_service_bundle: dict[str, object],
) -> None:
    service = messaging_service_bundle["service"]
    message_repository = messaging_service_bundle["message_repository"]
    reporter = _user(user_id=1, role=Role.CITIZEN)
    sender = _user(user_id=2, role=Role.CITIZEN)
    citizen = _user(user_id=3, role=Role.CITIZEN)
    status_event = _status_event(event_id=201, changed_by=citizen)
    report = _report(report_id=10, reporter=reporter, status_history=[status_event])
    message_repository.list_for_report.return_value = []

    result = service._resolve_recipient(report=report, sender=sender)
    
    assert result is None


# T5 — sender not valid → N messages all fail (one with no sender, one with role USER) →
#        no more messages → N events all fail (one with no changed_by, one with role USER) →
#        no more events → return None
def test_t5_all_messages_and_events_fail_returns_none(
    messaging_service_bundle: dict[str, object],
) -> None:
    service = messaging_service_bundle["service"]
    message_repository = messaging_service_bundle["message_repository"]
    reporter = _user(user_id=1, role=Role.CITIZEN)
    sender = _user(user_id=2, role=Role.CITIZEN)
    citizen = _user(user_id=3, role=Role.CITIZEN)
    messages = [
        _message(message_id=101, sender=None),
        _message(message_id=102, sender=citizen),
    ]
    status_events = [
        _status_event(event_id=201, changed_by=None),
        _status_event(event_id=202, changed_by=citizen),
    ]
    report = _report(report_id=10, reporter=reporter, status_history=status_events)
    message_repository.list_for_report.return_value = messages

    result = service._resolve_recipient(report=report, sender=sender)

    assert result is None


# T6 — sender not valid → no messages → no events → return None
def test_t6_no_messages_no_events_returns_none(
    messaging_service_bundle: dict[str, object],
) -> None:
    service = messaging_service_bundle["service"]
    message_repository = messaging_service_bundle["message_repository"]
    reporter = _user(user_id=1, role=Role.CITIZEN)
    sender = _user(user_id=2, role=Role.CITIZEN)
    report = _report(report_id=10, reporter=reporter)
    message_repository.list_for_report.return_value = []

    result = service._resolve_recipient(report=report, sender=sender)

    assert result is None
