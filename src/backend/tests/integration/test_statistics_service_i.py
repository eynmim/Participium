from __future__ import annotations

from datetime import datetime

import pytest

from participium.models.enums import ReportStatus
from participium.models.report import Report
from participium.services.statistics_service import StatisticsService
from tests.integration.conftest import make_category, make_user


pytestmark = pytest.mark.integration


# ---------------------------------------------------------------------------
# Seed helpers.
# ---------------------------------------------------------------------------

def _seed_report(
    session,
    *,
    category,
    reporter,
    status: ReportStatus,
    created_at: datetime,
    title: str = "A report",
    description: str = "Some description.",
) -> Report:
    report = Report(
        title=title,
        description=description,
        latitude=45.07,
        longitude=7.68,
        is_anonymous=False,
        status=status,
        reporter_id=reporter.id if reporter else None,
        category_id=category.id,
    )
    session.add(report)
    session.flush()
    # The model uses server_default=func.now() for created_at; override after
    # the row exists so we can drive the trend bucketing deterministically.
    report.created_at = created_at
    session.commit()
    return report


@pytest.fixture
def statistics_service(report_repo):
    return StatisticsService(report_repository=report_repo)


@pytest.fixture
def seeded_data(db_session):
    """Mixed dataset:

    - 2 categories: Roads, Waste
    - 3 reporters: alice (3 reports), bob (2 reports), deleted (1 report → None)
    - 6 reports across PENDING / ASSIGNED / IN_PROGRESS / SUSPENDED / RESOLVED / REJECTED
    """
    roads = make_category(db_session, "Roads")
    waste = make_category(db_session, "Waste")
    alice = make_user(db_session, username="alice", email="alice@example.com")
    bob = make_user(db_session, username="bob", email="bob@example.com")

    reports = [
        _seed_report(
            db_session, category=roads, reporter=alice,
            status=ReportStatus.ASSIGNED, created_at=datetime(2024, 1, 15),
        ),
        _seed_report(
            db_session, category=roads, reporter=alice,
            status=ReportStatus.IN_PROGRESS, created_at=datetime(2024, 1, 16),
        ),
        _seed_report(
            db_session, category=waste, reporter=alice,
            status=ReportStatus.RESOLVED, created_at=datetime(2024, 2, 10),
        ),
        _seed_report(
            db_session, category=waste, reporter=bob,
            status=ReportStatus.PENDING_APPROVAL, created_at=datetime(2024, 2, 12),
        ),
        _seed_report(
            db_session, category=roads, reporter=None,  # deleted reporter
            status=ReportStatus.SUSPENDED, created_at=datetime(2024, 3, 1),
        ),
        _seed_report(
            db_session, category=waste, reporter=bob,
            status=ReportStatus.REJECTED, created_at=datetime(2024, 3, 15),
        ),
    ]
    return {"alice": alice, "bob": bob, "roads": roads, "waste": waste, "reports": reports}


# ---------------------------------------------------------------------------
# public_statistics
# ---------------------------------------------------------------------------

class TestPublicStatistics:
    def test_returns_expected_top_level_keys(self, statistics_service, seeded_data):
        result = statistics_service.public_statistics()

        assert set(result.keys()) == {"reports_by_category", "trends", "total_reports"}

    def test_total_counts_only_public_reports(self, statistics_service, seeded_data):
        # Public statuses are ASSIGNED, IN_PROGRESS, SUSPENDED, RESOLVED → 4 reports.
        result = statistics_service.public_statistics()

        assert result["total_reports"] == 4

    def test_reports_by_category_excludes_pending_and_rejected(
        self, statistics_service, seeded_data
    ):
        result = statistics_service.public_statistics()

        # Roads has 3 public (ASSIGNED, IN_PROGRESS, SUSPENDED).
        # Waste has 1 public (RESOLVED). Pending Waste + Rejected Waste excluded.
        assert result["reports_by_category"] == {"Roads": 3, "Waste": 1}

    def test_trends_default_granularity_is_day(self, statistics_service, seeded_data):
        result = statistics_service.public_statistics()

        # Each bucket key should be YYYY-MM-DD for "day".
        for key in result["trends"]:
            datetime.strptime(key, "%Y-%m-%d")

    def test_trends_month_granularity_groups_by_year_month(
        self, statistics_service, seeded_data
    ):
        result = statistics_service.public_statistics(granularity="month")

        # Public months: Jan 2024 (2 reports), Feb 2024 (1 RESOLVED Waste),
        # Mar 2024 (1 SUSPENDED Roads).
        assert result["trends"] == {"2024-01": 2, "2024-02": 1, "2024-03": 1}

    def test_trends_week_granularity_uses_iso_week_format(
        self, statistics_service, seeded_data
    ):
        result = statistics_service.public_statistics(granularity="week")

        # ISO week format: YYYY-Www.
        for key in result["trends"]:
            year, _, week = key.partition("-W")
            assert year.isdigit() and week.isdigit() and len(week) == 2

    def test_trends_buckets_are_sorted(self, statistics_service, seeded_data):
        result = statistics_service.public_statistics(granularity="month")

        keys = list(result["trends"].keys())
        assert keys == sorted(keys)

    def test_returns_empty_aggregates_when_no_public_reports(
        self, statistics_service, db_session
    ):
        roads = make_category(db_session, "Roads")
        reporter = make_user(db_session, username="someone", email="some@example.com")
        _seed_report(
            db_session, category=roads, reporter=reporter,
            status=ReportStatus.PENDING_APPROVAL, created_at=datetime(2024, 1, 1),
        )

        result = statistics_service.public_statistics()

        assert result["total_reports"] == 0
        assert result["reports_by_category"] == {}
        assert result["trends"] == {}


# ---------------------------------------------------------------------------
# admin_statistics
# ---------------------------------------------------------------------------

class TestAdminStatistics:
    EXPECTED_KEYS = {
        "reports_by_status",
        "reports_by_type",
        "reports_by_type_and_status",
        "reports_by_reporter",
        "reports_by_reporter_and_type",
        "reports_by_reporter_type_and_status",
        "top_1_percent_by_type",
        "top_5_percent_by_type",
    }

    def test_returns_all_eight_top_level_keys(self, statistics_service, seeded_data):
        result = statistics_service.admin_statistics()

        assert set(result.keys()) == self.EXPECTED_KEYS

    def test_reports_by_status_counts_every_status(self, statistics_service, seeded_data):
        result = statistics_service.admin_statistics()

        # ReportStatus enum values are title-cased strings, e.g. "In Progress".
        assert result["reports_by_status"] == {
            "Pending Approval": 1,
            "Assigned": 1,
            "In Progress": 1,
            "Suspended": 1,
            "Resolved": 1,
            "Rejected": 1,
        }

    def test_reports_by_type_counts_all_reports_regardless_of_status(
        self, statistics_service, seeded_data
    ):
        result = statistics_service.admin_statistics()

        # 3 Roads + 3 Waste — both public and non-public combined.
        assert result["reports_by_type"] == {"Roads": 3, "Waste": 3}

    def test_reports_by_type_and_status_uses_pipe_separator(
        self, statistics_service, seeded_data
    ):
        result = statistics_service.admin_statistics()

        for key, count in result["reports_by_type_and_status"].items():
            assert " | " in key
            assert count >= 1

    def test_reporter_label_includes_username_and_id(
        self, statistics_service, seeded_data
    ):
        alice = seeded_data["alice"]
        bob = seeded_data["bob"]

        result = statistics_service.admin_statistics()

        alice_label = f"alice ({alice.id})"
        bob_label = f"bob ({bob.id})"
        assert alice_label in result["reports_by_reporter"]
        assert bob_label in result["reports_by_reporter"]
        assert result["reports_by_reporter"][alice_label] == 3
        assert result["reports_by_reporter"][bob_label] == 2

    def test_deleted_reporter_is_labelled_as_deleted_citizen(
        self, statistics_service, seeded_data
    ):
        result = statistics_service.admin_statistics()

        assert "Deleted Citizen" in result["reports_by_reporter"]
        assert result["reports_by_reporter"]["Deleted Citizen"] == 1

    def test_top_percent_breakdown_is_a_subset_of_reports_by_type(
        self, statistics_service, seeded_data
    ):
        result = statistics_service.admin_statistics()

        # Whatever shows up in top_5_percent_by_type must be a category that
        # also appears in reports_by_type.
        type_keys = set(result["reports_by_type"].keys())
        top_5_keys = set(result["top_5_percent_by_type"].keys())
        assert top_5_keys.issubset(type_keys)

    def test_empty_dataset_returns_zero_aggregates(self, statistics_service):
        result = statistics_service.admin_statistics()

        assert result["reports_by_status"] == {}
        assert result["reports_by_type"] == {}
        assert result["reports_by_reporter"] == {}
        assert result["top_1_percent_by_type"] == {}
        assert result["top_5_percent_by_type"] == {}
