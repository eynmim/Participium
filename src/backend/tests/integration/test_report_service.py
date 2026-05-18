from __future__ import annotations

import pytest
from io import BytesIO


from werkzeug.datastructures import FileStorage

from participium.core.exceptions import AuthorizationError, NotFoundError, ValidationError
from participium.models.enums import ReportStatus, Role
from tests.integration.conftest import make_category, make_user



from participium.services.report_service import ReportService
from participium.services.storage_service import StorageService
from participium.services.notification_service import NotificationService


@pytest.fixture
def storage_service():
    return StorageService()


@pytest.fixture
def notification_service(db_session, notification_repo, email_gateway):
    return NotificationService(
        session=db_session,
        notification_repository=notification_repo,
        email_gateway=email_gateway,
    )


@pytest.fixture
def report_service(
    db_session,
    report_repo,
    category_repo,
    storage_service,
    notification_service,
):
    return ReportService(
        session=db_session,
        report_repository=report_repo,
        category_repository=category_repo,
        storage_service=storage_service,
        notification_service=notification_service,
    )


pytestmark = pytest.mark.integration


def _make_photo(filename="photo.jpg"):
    return FileStorage(stream=BytesIO(b"data"), filename=filename, content_type="image/jpeg")


def _create_report(report_service, reporter, category_id, **kwargs):
    return report_service.create_report(
        reporter=reporter,
        category_id=category_id,
        title=kwargs.get("title", "Test Report"),
        description=kwargs.get("description", "A description"),
        latitude=kwargs.get("latitude", 45.0),
        longitude=kwargs.get("longitude", 9.0),
        photos=[_make_photo()],
        is_anonymous=kwargs.get("is_anonymous", False),
    )


#create report
def test_creates_with_pending_status(report_service, db_session):
    cat = make_category(db_session, "Create Cat")
    reporter = make_user(db_session, username="reporter1", email="rep1@e.com")
    report = _create_report(report_service, reporter, cat.id)
    assert report.id is not None
    assert report.status == ReportStatus.PENDING_APPROVAL
    assert report.reporter_id == reporter.id

def test_missing_title_raises(report_service, db_session):
    cat = make_category(db_session, "MissingTitle")
    reporter = make_user(db_session, username="rep_mt", email="rmt@e.com")
    with pytest.raises(ValidationError):
        report_service.create_report(reporter, cat.id, "", "desc", 1.0, 2.0, [_make_photo()])

def test_inactive_category_raises(report_service, db_session):
        cat = make_category(db_session, "Inactive Cat", is_active=False)
        reporter = make_user(db_session, username="rep_ic", email="ric@e.com")
        with pytest.raises(ValidationError, match="category"):
            report_service.create_report(reporter, cat.id, "T", "D", 1.0, 2.0, [_make_photo()])

def test_no_photos_raises(report_service, db_session):
    cat = make_category(db_session, "No Photos Cat")
    reporter = make_user(db_session, username="rep_np", email="rnp@e.com")
    with pytest.raises(ValidationError, match="photo"):
        report_service.create_report(reporter, cat.id, "T", "D", 1.0, 2.0, [])

def test_too_many_photos_raises(report_service, db_session):
    cat = make_category(db_session, "Too Many Cat")
    reporter = make_user(db_session, username="rep_tm", email="rtm@e.com")
    photos = [_make_photo() for _ in range(4)]
    with pytest.raises(ValidationError, match="3 photos"):
        report_service.create_report(reporter, cat.id, "T", "D", 1.0, 2.0, photos)


#get report
def test_returns_report(report_service, db_session):
    cat = make_category(db_session, "Get Cat")
    reporter = make_user(db_session, username="rep_get", email="rget@e.com")
    report = _create_report(report_service, reporter, cat.id)
    result = report_service.get_report(report.id)
    assert result.id == report.id

def test_missing_raises_not_found(report_service):
    with pytest.raises(NotFoundError):
        report_service.get_report(9999)


#get accessible report
def test_public_report_accessible_without_login(report_service, db_session):
    cat = make_category(db_session, "Access Cat")
    reporter = make_user(db_session, username="rep_acc", email="racc@e.com")
    admin = make_user(db_session, username="adm_acc", email="admacc@e.com", role=Role.ADMIN)
    report = _create_report(report_service, reporter, cat.id)
    report_service.assign_report(report.id, admin)
    public_report = report_service.get_report(report.id)
    result = report_service.get_accessible_report(public_report.id, None)
    assert result.id == public_report.id

def test_pending_report_inaccessible_without_login(report_service, db_session):
    cat = make_category(db_session, "Pend Acc Cat")
    reporter = make_user(db_session, username="rep_pend", email="rpend@e.com")
    report = _create_report(report_service, reporter, cat.id)
    with pytest.raises(AuthorizationError):
        report_service.get_accessible_report(report.id, None)

def test_reporter_can_access_own_pending(report_service, db_session):
    cat = make_category(db_session, "Own Pend Cat")
    reporter = make_user(db_session, username="rep_own", email="rown@e.com")
    report = _create_report(report_service, reporter, cat.id)
    result = report_service.get_accessible_report(report.id, reporter)
    assert result.id == report.id


#update status
def test_admin_rejects_with_note(report_service, db_session):
    cat = make_category(db_session, "Upd Cat")
    reporter = make_user(db_session, username="rep_upd", email="rupd@e.com")
    admin = make_user(db_session, username="adm_upd", email="adm@e.com", role=Role.ADMIN)
    report = _create_report(report_service, reporter, cat.id)
    updated = report_service.update_status(report.id, admin, "Rejected", note="Spam report")
    assert updated.status == ReportStatus.REJECTED
    assert updated.rejection_reason == "Spam report"

def test_citizen_cannot_update_status(report_service, db_session):
    cat = make_category(db_session, "Cit Upd Cat")
    citizen = make_user(db_session, username="cit_upd", email="citupd@e.com")
    report = _create_report(report_service, citizen, cat.id)
    with pytest.raises(AuthorizationError):
        report_service.update_status(report.id, citizen, "Assigned")

def test_rejection_without_note_raises(report_service, db_session):
    cat = make_category(db_session, "Rej No Note")
    reporter = make_user(db_session, username="rep_rnn", email="rrnn@e.com")
    admin = make_user(db_session, username="adm_rnn", email="admrnn@e.com", role=Role.ADMIN)
    report = _create_report(report_service, reporter, cat.id)
    with pytest.raises(ValidationError, match="Rejection reason"):
        report_service.update_status(report.id, admin, "Rejected")


#assign report
def test_admin_assigns_pending_report(report_service, db_session):
    cat = make_category(db_session, "Assign Cat")
    reporter = make_user(db_session, username="rep_asn", email="rasn@e.com")
    admin = make_user(db_session, username="adm_asn", email="admasn@e.com", role=Role.ADMIN)
    report = _create_report(report_service, reporter, cat.id)
    result = report_service.assign_report(report.id, admin)
    assert result.status == ReportStatus.ASSIGNED

def test_already_assigned_raises(report_service, db_session):
    cat = make_category(db_session, "Re-Assign Cat")
    reporter = make_user(db_session, username="rep_ra", email="rra@e.com")
    admin = make_user(db_session, username="adm_ra", email="admra@e.com", role=Role.ADMIN)
    report = _create_report(report_service, reporter, cat.id)
    report_service.assign_report(report.id, admin)
    with pytest.raises(ValidationError, match="pending"):
        report_service.assign_report(report.id, admin)


#follow report
def test_follow_public_report(report_service, report_repo, db_session):
    cat = make_category(db_session, "Follow Cat")
    reporter = make_user(db_session, username="rep_fol", email="rfol@e.com")
    follower = make_user(db_session, username="fol_user", email="fol@e.com")
    admin = make_user(db_session, username="adm_fol", email="admfol@e.com", role=Role.ADMIN)
    report = _create_report(report_service, reporter, cat.id)
    report_service.assign_report(report.id, admin)
    report_service.follow_report(report.id, follower)
    db_session.expire_all()
    fresh = report_repo.get_by_id(report.id)
    assert any(f.user_id == follower.id for f in fresh.followers)

def test_follow_pending_raises(report_service, db_session):
    cat = make_category(db_session, "Follow Pend Cat")
    reporter = make_user(db_session, username="rep_fp", email="rfp@e.com")
    user = make_user(db_session, username="fol_fp", email="folfp@e.com")
    report = _create_report(report_service, reporter, cat.id)
    with pytest.raises(ValidationError, match="published"):
        report_service.follow_report(report.id, user)

def test_unfollow_report(report_service, report_repo, db_session):
    cat = make_category(db_session, "Unfollow Cat")
    reporter = make_user(db_session, username="rep_uf", email="ruf@e.com")
    follower = make_user(db_session, username="fol_uf", email="foluf@e.com")
    admin = make_user(db_session, username="adm_uf", email="admuf@e.com", role=Role.ADMIN)
    report = _create_report(report_service, reporter, cat.id)
    report_service.assign_report(report.id, admin)
    report_service.follow_report(report.id, follower)
    report_service.unfollow_report(report.id, follower)
    db_session.expire_all()
    fresh = report_repo.get_by_id(report.id)
    assert not any(f.user_id == follower.id for f in fresh.followers)
