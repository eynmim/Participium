from __future__ import annotations

import pytest

from participium.core.exceptions import ValidationError
from participium.core.status_flow import ensure_transition_allowed
from participium.models.enums import ReportStatus

pytestmark = pytest.mark.unit

PENDING = ReportStatus.PENDING_APPROVAL
ASSIGNED = ReportStatus.ASSIGNED
IN_PROGRESS = ReportStatus.IN_PROGRESS
SUSPENDED = ReportStatus.SUSPENDED
REJECTED = ReportStatus.REJECTED
RESOLVED = ReportStatus.RESOLVED


#self transitions
@pytest.mark.parametrize("status", list(ReportStatus))
def test_self_transition_always_allowed(status):
    assert ensure_transition_allowed(status, status) is True


#allowed transitions
@pytest.mark.parametrize("next_status", [ASSIGNED, REJECTED])
def test_from_pending_approval(next_status):
    assert ensure_transition_allowed(PENDING, next_status) is True

@pytest.mark.parametrize("next_status", [IN_PROGRESS, SUSPENDED, RESOLVED])
def test_from_assigned(next_status):
    assert ensure_transition_allowed(ASSIGNED, next_status) is True

@pytest.mark.parametrize("next_status", [SUSPENDED, RESOLVED])
def test_from_in_progress(next_status):
    assert ensure_transition_allowed(IN_PROGRESS, next_status) is True

@pytest.mark.parametrize("next_status", [IN_PROGRESS, RESOLVED])
def test_from_suspended(next_status):
    assert ensure_transition_allowed(SUSPENDED, next_status) is True


#forbidden transitions
@pytest.mark.parametrize("next_status", [IN_PROGRESS, SUSPENDED, RESOLVED])
def test_from_pending_to_non_assigned(next_status):
    with pytest.raises(ValidationError):
        ensure_transition_allowed(PENDING, next_status)

@pytest.mark.parametrize("next_status", [PENDING, REJECTED])
def test_from_assigned_backwards(next_status):
    with pytest.raises(ValidationError):
        ensure_transition_allowed(ASSIGNED, next_status)

@pytest.mark.parametrize("next_status", [PENDING, ASSIGNED, REJECTED])
def test_from_in_progress_invalid(next_status):
    with pytest.raises(ValidationError):
        ensure_transition_allowed(IN_PROGRESS, next_status)

@pytest.mark.parametrize("next_status", [PENDING, ASSIGNED, REJECTED])
def test_from_suspended_invalid(next_status):
    with pytest.raises(ValidationError):
        ensure_transition_allowed(SUSPENDED, next_status)

@pytest.mark.parametrize("next_status", [PENDING, ASSIGNED, IN_PROGRESS, SUSPENDED, RESOLVED])
def test_from_rejected_terminal(next_status):
    with pytest.raises(ValidationError):
        ensure_transition_allowed(REJECTED, next_status)

@pytest.mark.parametrize("next_status", [PENDING, ASSIGNED, IN_PROGRESS, SUSPENDED, REJECTED])
def test_from_resolved_terminal(next_status):
    with pytest.raises(ValidationError):
        ensure_transition_allowed(RESOLVED, next_status)

def test_error_message_mentions_statuses():
    with pytest.raises(ValidationError, match="Pending Approval"):
        ensure_transition_allowed(PENDING, RESOLVED)
