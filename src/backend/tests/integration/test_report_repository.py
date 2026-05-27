from __future__ import annotations

from datetime import datetime
from io import BytesIO

import pytest
from werkzeug.datastructures import FileStorage

from participium.models.enums import ReportStatus, Role
from participium.models.report import Report, ReportFollower, ReportStatusHistory
from participium.repositories.report_repository import ReportRepository
from tests.integration.conftest import make_category, make_user

pytestmark = pytest.mark.integration


def _make_photo():
    return FileStorage(stream=BytesIO(b"img"), filename="photo.jpg", content_type="image/jpeg")


def _seed_report(session, reporter, category, status=ReportStatus.PENDING_APPROVAL, title="Test"):
    report = Report(
        title=title,
        description="Desc",
        latitude=45.0,
        longitude=9.0,
        is_anonymous=False,
        status=status,
        reporter_id=reporter.id,
        category_id=category.id,
    )
    session.add(report)
    session.commit()
    return report


@pytest.fixture
def repo(db_session):
    return ReportRepository(db_session)


class TestGetById:
    def test_returns_report(self, repo, db_session):
        cat = make_category(db_session, "GetById")
        user = make_user(db_session, username="gbid_u", email="gbid@e.com")
        report = _seed_report(db_session, user, cat)
        result = repo.get_by_id(report.id)
        assert result is not None
        assert result.id == report.id

    def test_missing_returns_none(self, repo):
        assert repo.get_by_id(99999) is None


class TestListReports:
    def test_public_only_excludes_pending(self, repo, db_session):
        cat = make_category(db_session, "LR Public")
        user = make_user(db_session, username="lr_u", email="lr@e.com")
        _seed_report(db_session, user, cat, status=ReportStatus.PENDING_APPROVAL)
        _seed_report(db_session, user, cat, status=ReportStatus.ASSIGNED)
        results = repo.list_reports(public_only=True)
        statuses = [r.status for r in results]
        assert ReportStatus.PENDING_APPROVAL not in statuses
        assert ReportStatus.ASSIGNED in statuses

    def test_filter_by_category(self, repo, db_session):
        cat1 = make_category(db_session, "LR Cat1")
        cat2 = make_category(db_session, "LR Cat2")
        user = make_user(db_session, username="lr_cat_u", email="lrcat@e.com")
        _seed_report(db_session, user, cat1, status=ReportStatus.ASSIGNED)
        _seed_report(db_session, user, cat2, status=ReportStatus.ASSIGNED)
        results = repo.list_reports(public_only=True, category_id=cat1.id)
        assert all(r.category_id == cat1.id for r in results)

    def test_filter_by_status(self, repo, db_session):
        cat = make_category(db_session, "LR Status")
        user = make_user(db_session, username="lr_st_u", email="lrst@e.com")
        _seed_report(db_session, user, cat, status=ReportStatus.ASSIGNED)
        _seed_report(db_session, user, cat, status=ReportStatus.RESOLVED)
        results = repo.list_reports(public_only=False, status=ReportStatus.ASSIGNED)
        assert all(r.status == ReportStatus.ASSIGNED for r in results)

    def test_sort_asc_returns_results(self, repo, db_session):
        cat = make_category(db_session, "LR Sort")
        user = make_user(db_session, username="lr_sort_u", email="lrsort@e.com")
        _seed_report(db_session, user, cat, status=ReportStatus.ASSIGNED, title="First")
        _seed_report(db_session, user, cat, status=ReportStatus.ASSIGNED, title="Second")
        results = repo.list_reports(public_only=True, sort="asc")
        assert len(results) >= 2

    def test_sort_desc_returns_results(self, repo, db_session):
        cat = make_category(db_session, "LR SortD")
        user = make_user(db_session, username="lr_sortd_u", email="lrsortd@e.com")
        _seed_report(db_session, user, cat, status=ReportStatus.ASSIGNED, title="First")
        _seed_report(db_session, user, cat, status=ReportStatus.ASSIGNED, title="Second")
        results = repo.list_reports(public_only=True, sort="desc")
        assert len(results) >= 2

    def test_filter_by_date_from(self, repo, db_session):
        cat = make_category(db_session, "LR DateFrom")
        user = make_user(db_session, username="lr_df_u", email="lrdf@e.com")
        _seed_report(db_session, user, cat, status=ReportStatus.ASSIGNED)
        future = datetime(2099, 1, 1)
        results = repo.list_reports(public_only=True, date_from=future)
        assert len(results) == 0

    def test_filter_by_date_to(self, repo, db_session):
        cat = make_category(db_session, "LR DateTo")
        user = make_user(db_session, username="lr_dt_u", email="lrdt@e.com")
        _seed_report(db_session, user, cat, status=ReportStatus.ASSIGNED)
        past = datetime(2000, 1, 1)
        results = repo.list_reports(public_only=True, date_to=past)
        assert len(results) == 0


class TestListPending:
    def test_returns_only_pending(self, repo, db_session):
        cat = make_category(db_session, "Pending Cat")
        user = make_user(db_session, username="pend_u", email="pend@e.com")
        _seed_report(db_session, user, cat, status=ReportStatus.PENDING_APPROVAL)
        _seed_report(db_session, user, cat, status=ReportStatus.ASSIGNED)
        results = repo.list_pending()
        assert all(r.status == ReportStatus.PENDING_APPROVAL for r in results)

    def test_filter_by_category(self, repo, db_session):
        cat1 = make_category(db_session, "Pend Cat1")
        cat2 = make_category(db_session, "Pend Cat2")
        user = make_user(db_session, username="pend_cat_u", email="pendcat@e.com")
        _seed_report(db_session, user, cat1)
        _seed_report(db_session, user, cat2)
        results = repo.list_pending(category_id=cat1.id)
        assert all(r.category_id == cat1.id for r in results)

    def test_filter_by_date_from(self, repo, db_session):
        cat = make_category(db_session, "Pend DF")
        user = make_user(db_session, username="pend_df_u", email="penddf@e.com")
        _seed_report(db_session, user, cat)
        future = datetime(2099, 1, 1)
        results = repo.list_pending(date_from=future)
        assert len(results) == 0

    def test_filter_by_date_to(self, repo, db_session):
        cat = make_category(db_session, "Pend DT")
        user = make_user(db_session, username="pend_dt_u", email="penddt@e.com")
        _seed_report(db_session, user, cat)
        past = datetime(2000, 1, 1)
        results = repo.list_pending(date_to=past)
        assert len(results) == 0


class TestListUserReports:
    def test_returns_reports_for_user(self, repo, db_session):
        cat = make_category(db_session, "UserRep Cat")
        u1 = make_user(db_session, username="ur_u1", email="uru1@e.com")
        u2 = make_user(db_session, username="ur_u2", email="uru2@e.com")
        _seed_report(db_session, u1, cat)
        _seed_report(db_session, u2, cat)
        results = repo.list_user_reports(u1.id)
        assert all(r.reporter_id == u1.id for r in results)


class TestListForCategory:
    def test_excludes_pending(self, repo, db_session):
        cat = make_category(db_session, "ForCat Cat")
        user = make_user(db_session, username="fc_u", email="fc@e.com")
        _seed_report(db_session, user, cat, status=ReportStatus.PENDING_APPROVAL)
        _seed_report(db_session, user, cat, status=ReportStatus.ASSIGNED)
        results = repo.list_for_category(cat.id)
        statuses = [r.status for r in results]
        assert ReportStatus.PENDING_APPROVAL not in statuses

    def test_none_category_returns_all_non_pending(self, repo, db_session):
        cat = make_category(db_session, "ForCat All")
        user = make_user(db_session, username="fca_u", email="fca@e.com")
        _seed_report(db_session, user, cat, status=ReportStatus.ASSIGNED)
        results = repo.list_for_category(None)
        assert len(results) >= 1


class TestListOperatorReports:
    def test_operator_gets_own_category(self, repo, db_session):
        cat = make_category(db_session, "Op Cat")
        user = make_user(db_session, username="op_rep_u", email="opru@e.com")
        _seed_report(db_session, user, cat, status=ReportStatus.ASSIGNED)
        results = repo.list_operator_reports(Role.OPERATOR, cat.id)
        assert all(r.category_id == cat.id for r in results)

    def test_admin_gets_all(self, repo, db_session):
        cat1 = make_category(db_session, "Admin Cat1")
        cat2 = make_category(db_session, "Admin Cat2")
        user = make_user(db_session, username="adm_rep_u", email="admru@e.com")
        _seed_report(db_session, user, cat1, status=ReportStatus.ASSIGNED)
        _seed_report(db_session, user, cat2, status=ReportStatus.RESOLVED)
        results = repo.list_operator_reports(Role.ADMIN, None)
        cat_ids = {r.category_id for r in results}
        assert cat1.id in cat_ids
        assert cat2.id in cat_ids


class TestFollowerOps:
    def test_add_and_get_follower(self, repo, db_session):
        cat = make_category(db_session, "Follow Repo Cat")
        reporter = make_user(db_session, username="fol_rep", email="folrep@e.com")
        follower_user = make_user(db_session, username="fol_usr", email="folusr@e.com")
        report = _seed_report(db_session, reporter, cat, status=ReportStatus.ASSIGNED)
        repo.add_follower(ReportFollower(report_id=report.id, user_id=follower_user.id))
        db_session.flush()
        result = repo.get_follower(report.id, follower_user.id)
        assert result is not None
        assert result.user_id == follower_user.id

    def test_remove_follower(self, repo, db_session):
        cat = make_category(db_session, "Unfol Cat")
        reporter = make_user(db_session, username="uf_rep", email="ufrep@e.com")
        follower_user = make_user(db_session, username="uf_usr", email="ufusr@e.com")
        report = _seed_report(db_session, reporter, cat, status=ReportStatus.ASSIGNED)
        follower = ReportFollower(report_id=report.id, user_id=follower_user.id)
        repo.add_follower(follower)
        db_session.flush()
        repo.remove_follower(follower)
        db_session.flush()
        assert repo.get_follower(report.id, follower_user.id) is None

    def test_list_followers(self, repo, db_session):
        cat = make_category(db_session, "ListFol Cat")
        reporter = make_user(db_session, username="lf_rep", email="lfrep@e.com")
        u1 = make_user(db_session, username="lf_u1", email="lfu1@e.com")
        u2 = make_user(db_session, username="lf_u2", email="lfu2@e.com")
        report = _seed_report(db_session, reporter, cat, status=ReportStatus.ASSIGNED)
        repo.add_follower(ReportFollower(report_id=report.id, user_id=u1.id))
        repo.add_follower(ReportFollower(report_id=report.id, user_id=u2.id))
        db_session.flush()
        followers = repo.list_followers(report.id)
        user_ids = {f.user_id for f in followers}
        assert u1.id in user_ids
        assert u2.id in user_ids


class TestListAll:
    def test_returns_all_statuses(self, repo, db_session):
        cat = make_category(db_session, "All Cat")
        user = make_user(db_session, username="all_u", email="all@e.com")
        _seed_report(db_session, user, cat, status=ReportStatus.PENDING_APPROVAL)
        _seed_report(db_session, user, cat, status=ReportStatus.RESOLVED)
        results = repo.list_all()
        statuses = {r.status for r in results}
        assert ReportStatus.PENDING_APPROVAL in statuses
        assert ReportStatus.RESOLVED in statuses
