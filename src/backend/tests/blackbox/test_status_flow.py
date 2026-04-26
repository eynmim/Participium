from __future__ import annotations

import pytest

from participium.core.exceptions import ValidationError
from participium.core.status_flow import ensure_transition_allowed
from participium.models.enums import ReportStatus


@pytest.mark.skip(reason="Disabled.")
@pytest.mark.parametrize("current_status, next_status", [
    (ReportStatus.PENDING_APPROVAL, ReportStatus.PENDING_APPROVAL),
    (ReportStatus.PENDING_APPROVAL, ReportStatus.ASSIGNED),
    (ReportStatus.PENDING_APPROVAL, ReportStatus.REJECTED),

    (ReportStatus.ASSIGNED, ReportStatus.ASSIGNED),
    (ReportStatus.ASSIGNED, ReportStatus.IN_PROGRESS),
    (ReportStatus.ASSIGNED, ReportStatus.SUSPENDED),
    (ReportStatus.ASSIGNED, ReportStatus.RESOLVED),

    (ReportStatus.IN_PROGRESS, ReportStatus.IN_PROGRESS),
    (ReportStatus.IN_PROGRESS, ReportStatus.SUSPENDED),
    (ReportStatus.IN_PROGRESS, ReportStatus.RESOLVED),

    (ReportStatus.SUSPENDED, ReportStatus.SUSPENDED),
    (ReportStatus.SUSPENDED, ReportStatus.IN_PROGRESS),
    (ReportStatus.SUSPENDED, ReportStatus.RESOLVED),

    (ReportStatus.REJECTED, ReportStatus.REJECTED),

    (ReportStatus.RESOLVED, ReportStatus.RESOLVED),
])
def test_all_valid_transitions(current_status, next_status):
    assert ensure_transition_allowed(current_status, next_status) is True

@pytest.mark.skip(reason="Disabled.")
@pytest.mark.parametrize("current_status, next_status", [
    (ReportStatus.PENDING_APPROVAL, ReportStatus.RESOLVED),
    (ReportStatus.ASSIGNED, ReportStatus.PENDING_APPROVAL),
    (ReportStatus.IN_PROGRESS, ReportStatus.REJECTED),
    (ReportStatus.SUSPENDED, ReportStatus.ASSIGNED),
    (ReportStatus.REJECTED, ReportStatus.IN_PROGRESS),
    (ReportStatus.RESOLVED, ReportStatus.SUSPENDED),
])
def test_invalid_transitions(current_status, next_status):
    with pytest.raises(ValidationError):
        ensure_transition_allowed(current_status, next_status)
