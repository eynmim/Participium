from __future__ import annotations

from participium.services.report_service import ReportService
from participium.core.exceptions import AuthorizationError, NotFoundError, ValidationError

from participium.models.report import Report
import pytest


# Fixture assumptions for this black-box draft

# Expected seeded users:
# - ADMIN_USER: administrator allowed to update report statuses
# - OPERATOR_USER: municipal operator allowed to update report statuses
# - CITIZEN_USER: normal citizen, not allowed to update report statuses

# Expected seeded reports:
# - REPORT_PENDING: existing report in status "Pending Approval"
# - REPORT_ASSIGNED: existing report in status "Assigned"
# - REPORT_IN_PROGRESS: existing report in status "In Progress"
# - REPORT_SUSPENDED: existing report in status "Suspended"
# - REPORT_REJECTED: existing report in status "Rejected"



@pytest.fixture
def seeded_update_status_context() -> dict:
    return {
        "ADMIN_USER_NAME": "admin.user",
        "OPERATOR_USER_NAME": "operator.user",
        "CITIZEN_USER_NAME": "citizen.user",
        "REPORT_PENDING_ID": 601,
        "REPORT_ASSIGNED_ID": 602,
        "REPORT_IN_PROGRESS_ID": 603,
        "REPORT_SUSPENDED_ID": 604,
        "REPORT_REJECTED_ID": 605,
        "UNKNOWN_REPORT_ID": 999999,
    }


@pytest.mark.skip(reason="Disabled.")
def test_update_status_pending_to_assigned_success(seeded_update_status_context: dict) -> None:
    service = ReportService()

    updated = service.update_status(
        report_id=seeded_update_status_context["REPORT_PENDING_ID"],
        operator_name=seeded_update_status_context["OPERATOR_USER_NAME"],
        next_status_value="Assigned",
    )

    assert isinstance(updated, Report)
    assert updated.id == seeded_update_status_context["REPORT_PENDING_ID"]
    assert updated.status.value == "Assigned"


@pytest.mark.skip(reason="Disabled.")
def test_update_status_pending_to_rejected_with_note_success(seeded_update_status_context: dict) -> None:
    service = ReportService()

    updated = service.update_status(
        report_id=seeded_update_status_context["REPORT_PENDING_ID"],
        operator_name=seeded_update_status_context["OPERATOR_USER_NAME"],
        next_status_value="Rejected",
        note="Duplicate report",
    )

    assert isinstance(updated, Report)
    assert updated.id == seeded_update_status_context["REPORT_PENDING_ID"]
    assert updated.status.value == "Rejected"
    assert updated.rejection_reason == "Duplicate report"


@pytest.mark.skip(reason="Disabled.")
def test_update_status_assigned_to_in_progress_success(seeded_update_status_context: dict) -> None:
    service = ReportService()

    updated = service.update_status(
        report_id=seeded_update_status_context["REPORT_ASSIGNED_ID"],
        operator_name=seeded_update_status_context["OPERATOR_USER_NAME"],
        next_status_value="In Progress",
    )

    assert isinstance(updated, Report)
    assert updated.status.value == "In Progress"


@pytest.mark.skip(reason="Disabled.")
def test_update_status_in_progress_to_suspended_success(seeded_update_status_context: dict) -> None:
    service = ReportService()

    updated = service.update_status(
        report_id=seeded_update_status_context["REPORT_IN_PROGRESS_ID"],
        operator_name=seeded_update_status_context["OPERATOR_USER_NAME"],
        next_status_value="Suspended",
    )

    assert isinstance(updated, Report)
    assert updated.status.value == "Suspended"


@pytest.mark.skip(reason="Disabled.")
def test_update_status_suspended_to_resolved_success(seeded_update_status_context: dict) -> None:
    service = ReportService()

    updated = service.update_status(
        report_id=seeded_update_status_context["REPORT_SUSPENDED_ID"],
        operator_name=seeded_update_status_context["ADMIN_USER_NAME"],
        next_status_value="Resolved",
    )

    assert isinstance(updated, Report)
    assert updated.status.value == "Resolved"


@pytest.mark.skip(reason="Disabled.")
def test_update_status_citizen_not_allowed(seeded_update_status_context: dict) -> None:
    service = ReportService()

    with pytest.raises(AuthorizationError):
        service.update_status(
            report_id=seeded_update_status_context["REPORT_PENDING_ID"],
            operator_name=seeded_update_status_context["CITIZEN_USER_NAME"],
            next_status_value="Assigned",
        )


@pytest.mark.skip(reason="Disabled.")
def test_update_status_unknown_report(seeded_update_status_context: dict) -> None:
    service = ReportService()

    with pytest.raises(NotFoundError):
        service.update_status(
            report_id=seeded_update_status_context["UNKNOWN_REPORT_ID"],
            operator_name=seeded_update_status_context["ADMIN_USER_NAME"],
            next_status_value="Assigned",
        )


@pytest.mark.skip(reason="Disabled.")
def test_update_status_invalid_status_value(seeded_update_status_context: dict) -> None:
    service = ReportService()

    with pytest.raises(ValidationError):
        service.update_status(
            report_id=seeded_update_status_context["REPORT_PENDING_ID"],
            operator_name=seeded_update_status_context["ADMIN_USER_NAME"],
            next_status_value="NotARealStatus",
        )


@pytest.mark.skip(reason="Disabled.")
def test_update_status_rejection_without_note(seeded_update_status_context: dict) -> None:
    service = ReportService()

    with pytest.raises(ValidationError):
        service.update_status(
            report_id=seeded_update_status_context["REPORT_PENDING_ID"],
            operator_name=seeded_update_status_context["OPERATOR_USER_NAME"],
            next_status_value="Rejected",
            note=None,
        )


@pytest.mark.skip(reason="Disabled.")
def test_update_status_rejection_with_empty_note(seeded_update_status_context: dict) -> None:
    service = ReportService()

    with pytest.raises(ValidationError):
        service.update_status(
            report_id=seeded_update_status_context["REPORT_PENDING_ID"],
            operator_name=seeded_update_status_context["OPERATOR_USER_NAME"],
            next_status_value="Rejected",
            note="",
        )


@pytest.mark.skip(reason="Disabled.")
def test_update_status_invalid_transition_pending_to_resolved(seeded_update_status_context: dict) -> None:
    service = ReportService()

    with pytest.raises(ValidationError):
        service.update_status(
            report_id=seeded_update_status_context["REPORT_PENDING_ID"],
            operator_name=seeded_update_status_context["OPERATOR_USER_NAME"],
            next_status_value="Resolved",
        )


@pytest.mark.skip(reason="Disabled.")
def test_update_status_invalid_transition_rejected_to_in_progress(seeded_update_status_context: dict) -> None:
    service = ReportService()

    with pytest.raises(ValidationError):
        service.update_status(
            report_id=seeded_update_status_context["REPORT_REJECTED_ID"],
            operator_name=seeded_update_status_context["ADMIN_USER_NAME"],
            next_status_value="In Progress",
        )