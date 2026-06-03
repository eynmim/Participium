from __future__ import annotations

from unittest.mock import Mock

import pytest

from participium.core.exceptions import AuthorizationError, NotFoundError, ValidationError
from participium.models.enums import ReportStatus, Role
from participium.services.report_service import ReportService

pytestmark = pytest.mark.unit


def _make_user(id=1, role=Role.CITIZEN, category_id=None):
    u = Mock()
    u.id = id
    u.role = role
    u.category_id = category_id
    return u


def _make_category(id=5, is_active=True, name="Roads"):
    c = Mock()
    c.id = id
    c.is_active = is_active
    c.name = name
    return c


def _make_report(id=10, status=ReportStatus.PENDING_APPROVAL, category_id=5, reporter_id=1,
                 reporter=None, followers=None):
    r = Mock()
    r.id = id
    r.status = status
    r.category_id = category_id
    r.reporter_id = reporter_id
    r.reporter = reporter
    r.followers = followers or []
    r.category = _make_category()
    r.created_at = Mock()
    r.created_at.isoformat.return_value = "2024-01-01T00:00:00"
    r.title = "Test"
    r.latitude = 45.0
    r.longitude = 9.0
    r.rejection_reason = None
    return r


def _make_photo(filename="photo.jpg", content_type="image/jpeg"):
    p = Mock()
    p.filename = filename
    p.content_type = content_type
    return p


@pytest.fixture
def bundle():
    session = Mock()
    report_repo = Mock()
    cat_repo = Mock()
    storage = Mock()
    notif_svc = Mock()
    service = ReportService(
        session=session,
        report_repository=report_repo,
        category_repository=cat_repo,
        storage_service=storage,
        notification_service=notif_svc,
    )
    return {
        "service": service,
        "session": session,
        "report_repo": report_repo,
        "cat_repo": cat_repo,
        "storage": storage,
        "notif_svc": notif_svc,
    }


#get report
def test_returns_report(bundle):
    report = _make_report()
    bundle["report_repo"].get_by_id.return_value = report
    assert bundle["service"].get_report(10) is report

def test_missing_raises_not_found(bundle):
    bundle["report_repo"].get_by_id.return_value = None
    with pytest.raises(NotFoundError):
        bundle["service"].get_report(999)


#get accessible report
def test_public_report_accessible_without_user(bundle):
    report = _make_report(status=ReportStatus.ASSIGNED)
    bundle["report_repo"].get_by_id.return_value = report
    result = bundle["service"].get_accessible_report(10, None)
    assert result is report

def test_pending_report_inaccessible_without_user(bundle):
    report = _make_report(status=ReportStatus.PENDING_APPROVAL)
    bundle["report_repo"].get_by_id.return_value = report
    with pytest.raises(AuthorizationError):
        bundle["service"].get_accessible_report(10, None)

def test_reporter_can_access_own_report(bundle):
    report = _make_report(status=ReportStatus.PENDING_APPROVAL, reporter_id=1)
    bundle["report_repo"].get_by_id.return_value = report
    user = _make_user(id=1)
    result = bundle["service"].get_accessible_report(10, user)
    assert result is report

def test_admin_can_access_any_report(bundle):
    report = _make_report(status=ReportStatus.PENDING_APPROVAL, reporter_id=99)
    bundle["report_repo"].get_by_id.return_value = report
    admin = _make_user(role=Role.ADMIN)
    result = bundle["service"].get_accessible_report(10, admin)
    assert result is report

def test_operator_same_category_can_access(bundle):
    report = _make_report(status=ReportStatus.PENDING_APPROVAL, category_id=5)
    bundle["report_repo"].get_by_id.return_value = report
    op = _make_user(role=Role.OPERATOR, category_id=5)
    result = bundle["service"].get_accessible_report(10, op)
    assert result is report

def test_operator_non_reporter_same_category_can_access(bundle):
    # reporter_id=99 ensures the operator doesn't short-circuit via reporter check
    report = _make_report(status=ReportStatus.PENDING_APPROVAL, category_id=5, reporter_id=99)
    bundle["report_repo"].get_by_id.return_value = report
    op = _make_user(id=2, role=Role.OPERATOR, category_id=5)
    result = bundle["service"].get_accessible_report(10, op)
    assert result is report

def test_operator_different_category_raises(bundle):
    report = _make_report(status=ReportStatus.PENDING_APPROVAL, category_id=5, reporter_id=99)
    bundle["report_repo"].get_by_id.return_value = report
    op = _make_user(id=2, role=Role.OPERATOR, category_id=99)
    with pytest.raises(AuthorizationError):
        bundle["service"].get_accessible_report(10, op)


# create report
def _setup_valid(bundle):
    bundle["cat_repo"].get_by_id.return_value = _make_category()
    bundle["storage"].save.return_value = "stored.jpg"
    report = _make_report()
    bundle["report_repo"].get_by_id.return_value = report
    return report

def test_success(bundle):
    _setup_valid(bundle)
    reporter = _make_user()
    result = bundle["service"].create_report(
        reporter, 5, "Title", "Desc", 45.0, 9.0,
        [_make_photo()], False
    )
    bundle["report_repo"].add.assert_called()
    bundle["session"].commit.assert_called()

def test_missing_category_raises(bundle):
    bundle["cat_repo"].get_by_id.return_value = None
    with pytest.raises(ValidationError, match="category"):
        bundle["service"].create_report(_make_user(), None, "T", "D", 1.0, 2.0, [_make_photo()])

def test_invalid_category_id_raises(bundle):
    with pytest.raises(ValidationError, match="category"):
        bundle["service"].create_report(_make_user(), "abc", "T", "D", 1.0, 2.0, [_make_photo()])

def test_inactive_category_raises(bundle):
    bundle["cat_repo"].get_by_id.return_value = _make_category(is_active=False)
    with pytest.raises(ValidationError, match="category"):
        bundle["service"].create_report(_make_user(), 5, "T", "D", 1.0, 2.0, [_make_photo()])

def test_missing_title_raises(bundle):
    bundle["cat_repo"].get_by_id.return_value = _make_category()
    with pytest.raises(ValidationError, match="Title"):
        bundle["service"].create_report(_make_user(), 5, "", "Desc", 1.0, 2.0, [_make_photo()])

def test_missing_description_raises(bundle):
    bundle["cat_repo"].get_by_id.return_value = _make_category()
    with pytest.raises(ValidationError):
        bundle["service"].create_report(_make_user(), 5, "Title", None, 1.0, 2.0, [_make_photo()])

def test_missing_latitude_raises(bundle):
    bundle["cat_repo"].get_by_id.return_value = _make_category()
    with pytest.raises(ValidationError, match="Latitude"):
        bundle["service"].create_report(_make_user(), 5, "T", "D", None, 9.0, [_make_photo()])

def test_invalid_coordinates_raise(bundle):
    bundle["cat_repo"].get_by_id.return_value = _make_category()
    with pytest.raises(ValidationError, match="valid numbers"):
        bundle["service"].create_report(_make_user(), 5, "T", "D", "bad", "bad", [_make_photo()])

def test_no_photos_raises(bundle):
    bundle["cat_repo"].get_by_id.return_value = _make_category()
    with pytest.raises(ValidationError, match="photo"):
        bundle["service"].create_report(_make_user(), 5, "T", "D", 1.0, 2.0, [])

def test_photos_without_filename_raises(bundle):
    bundle["cat_repo"].get_by_id.return_value = _make_category()
    with pytest.raises(ValidationError, match="photo"):
        bundle["service"].create_report(_make_user(), 5, "T", "D", 1.0, 2.0, [_make_photo(filename="")])

def test_too_many_photos_raises(bundle):
    bundle["cat_repo"].get_by_id.return_value = _make_category()
    photos = [_make_photo() for _ in range(4)]
    with pytest.raises(ValidationError, match="3 photos"):
        bundle["service"].create_report(_make_user(), 5, "T", "D", 1.0, 2.0, photos)


#update status:
def test_citizen_cannot_update(bundle):
    citizen = _make_user(role=Role.CITIZEN)
    with pytest.raises(AuthorizationError):
        bundle["service"].update_status(10, citizen, "Assigned")

def test_invalid_status_raises(bundle):
    report = _make_report(status=ReportStatus.PENDING_APPROVAL)
    bundle["report_repo"].get_by_id.return_value = report
    op = _make_user(role=Role.ADMIN)
    with pytest.raises(ValidationError, match="Invalid report status"):
        bundle["service"].update_status(10, op, "NotAStatus")

def test_rejection_without_note_raises(bundle):
    report = _make_report(status=ReportStatus.PENDING_APPROVAL)
    bundle["report_repo"].get_by_id.return_value = report
    op = _make_user(role=Role.ADMIN)
    with pytest.raises(ValidationError, match="Rejection reason"):
        bundle["service"].update_status(10, op, "Rejected")

def test_valid_transition_commits(bundle):
    report = _make_report(status=ReportStatus.PENDING_APPROVAL, reporter=_make_user())
    bundle["report_repo"].get_by_id.return_value = report
    op = _make_user(role=Role.ADMIN)
    bundle["service"].update_status(10, op, "Rejected", note="Spam")
    bundle["session"].commit.assert_called()

def test_operator_wrong_category_raises(bundle):
    report = _make_report(status=ReportStatus.PENDING_APPROVAL, category_id=5, reporter_id=99)
    bundle["report_repo"].get_by_id.return_value = report
    op = _make_user(id=2, role=Role.OPERATOR, category_id=99)
    with pytest.raises(AuthorizationError):
        bundle["service"].update_status(10, op, "Rejected", note="Reason")


#assign report
def test_citizen_cannot_assign(bundle):
    with pytest.raises(AuthorizationError):
        bundle["service"].assign_report(10, _make_user(role=Role.CITIZEN))

def test_non_pending_cannot_be_assigned(bundle):
    report = _make_report(status=ReportStatus.ASSIGNED)
    bundle["report_repo"].get_by_id.return_value = report
    op = _make_user(role=Role.ADMIN)
    with pytest.raises(ValidationError, match="pending"):
        bundle["service"].assign_report(10, op)

def test_admin_assigns_successfully(bundle):
    reporter = _make_user(id=1)
    report = _make_report(status=ReportStatus.PENDING_APPROVAL, reporter=reporter)
    bundle["report_repo"].get_by_id.return_value = report
    op = _make_user(role=Role.ADMIN)
    bundle["service"].assign_report(10, op)
    bundle["session"].commit.assert_called()


#follow unfollow report
def test_follow_non_public_raises(bundle):
    report = _make_report(status=ReportStatus.PENDING_APPROVAL)
    bundle["report_repo"].get_by_id.return_value = report
    with pytest.raises(ValidationError, match="published"):
        bundle["service"].follow_report(10, _make_user())

def test_follow_public_report(bundle):
    report = _make_report(status=ReportStatus.ASSIGNED)
    bundle["report_repo"].get_by_id.return_value = report
    bundle["report_repo"].get_follower.return_value = None
    bundle["service"].follow_report(10, _make_user())
    bundle["report_repo"].add_follower.assert_called_once()

def test_follow_already_followed_noop(bundle):
    report = _make_report(status=ReportStatus.ASSIGNED)
    bundle["report_repo"].get_by_id.return_value = report
    bundle["report_repo"].get_follower.return_value = Mock()
    bundle["service"].follow_report(10, _make_user())
    bundle["report_repo"].add_follower.assert_not_called()

def test_unfollow_existing_follower(bundle):
    report = _make_report(status=ReportStatus.ASSIGNED)
    bundle["report_repo"].get_by_id.return_value = report
    follower = Mock()
    bundle["report_repo"].get_follower.return_value = follower
    bundle["service"].unfollow_report(10, _make_user())
    bundle["report_repo"].remove_follower.assert_called_once_with(follower)

def test_unfollow_not_following_noop(bundle):
    report = _make_report(status=ReportStatus.ASSIGNED)
    bundle["report_repo"].get_by_id.return_value = report
    bundle["report_repo"].get_follower.return_value = None
    bundle["service"].unfollow_report(10, _make_user())
    bundle["report_repo"].remove_follower.assert_not_called()


#is public
@pytest.mark.parametrize("status", [
    ReportStatus.ASSIGNED, ReportStatus.IN_PROGRESS,
    ReportStatus.SUSPENDED, ReportStatus.RESOLVED,
])
def test_public_statuses(status):
    report = _make_report(status=status)
    assert ReportService.is_public(report) is True

@pytest.mark.parametrize("status", [ReportStatus.PENDING_APPROVAL, ReportStatus.REJECTED])
def test_non_public_statuses(status):
    report = _make_report(status=status)
    assert ReportService.is_public(report) is False


#recipients
def test_includes_reporter_and_followers():
    reporter = _make_user(id=1)
    follower_user = _make_user(id=2)
    follower = Mock()
    follower.user = follower_user
    report = _make_report(reporter=reporter, followers=[follower])
    recipients = ReportService._recipients(report)
    assert reporter in recipients
    assert follower_user in recipients

def test_excludes_none_reporter():
    report = _make_report(reporter=None, followers=[])
    recipients = ReportService._recipients(report)
    assert None not in recipients


#export rows
def test_returns_list_of_dicts(bundle):
    report = _make_report(status=ReportStatus.ASSIGNED)
    bundle["report_repo"].list_reports.return_value = [report]
    rows = bundle["service"].export_rows()
    assert len(rows) == 1
    assert "id" in rows[0]
    assert "title" in rows[0]
    assert "status" in rows[0]


#list user reports
def test_delegates_to_repo(bundle):
    user = _make_user()
    reports = [_make_report()]
    bundle["report_repo"].list_user_reports.return_value = reports
    result = bundle["service"].list_user_reports(user)
    bundle["report_repo"].list_user_reports.assert_called_once_with(user.id)
    assert result == reports

def test_returns_empty_list_when_none(bundle):
    user = _make_user()
    bundle["report_repo"].list_user_reports.return_value = []
    result = bundle["service"].list_user_reports(user)
    assert result == []


#list pending reports
def test_delegates_all_filters(bundle):
    filters = {"category_id": 5, "date_from": None, "date_to": None}
    expected = [_make_report()]
    bundle["report_repo"].list_pending.return_value = expected
    result = bundle["service"].list_pending_reports(filters)
    bundle["report_repo"].list_pending.assert_called_once_with(
        category_id=5, date_from=None, date_to=None
    )
    assert result == expected

def test_empty_filters_pass_none_values(bundle):
    bundle["report_repo"].list_pending.return_value = []
    result = bundle["service"].list_pending_reports({})
    bundle["report_repo"].list_pending.assert_called_once_with(
        category_id=None, date_from=None, date_to=None
    )
    assert result == []


#list operator reports
def test_delegates_role_and_category(bundle):
    op = _make_user(role=Role.OPERATOR, category_id=3)
    expected = [_make_report()]
    bundle["report_repo"].list_operator_reports.return_value = expected
    result = bundle["service"].list_operator_reports(op)
    bundle["report_repo"].list_operator_reports.assert_called_once_with(Role.OPERATOR, 3)
    assert result == expected


#ensure operator category access
def test_admin_passes():
    admin = _make_user(role=Role.ADMIN)
    report = _make_report()
    ReportService._ensure_operator_category_access(admin, report)

def test_operator_same_category_passes():
    op = _make_user(role=Role.OPERATOR, category_id=5)
    report = _make_report(category_id=5)
    ReportService._ensure_operator_category_access(op, report)

def test_operator_different_category_raises():
    op = _make_user(role=Role.OPERATOR, category_id=99)
    report = _make_report(category_id=5)
    with pytest.raises(AuthorizationError):
        ReportService._ensure_operator_category_access(op, report)

def test_citizen_role_raises():
    citizen = _make_user(role=Role.CITIZEN)
    report = _make_report()
    with pytest.raises(AuthorizationError, match="operators and admins"):
        ReportService._ensure_operator_category_access(citizen, report)
