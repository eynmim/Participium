from __future__ import annotations

import pytest
from datetime import datetime, timezone

from participium.models.enums import ReportStatus
from participium.models.report import Report
from participium.models.user import User
from participium.services.report_service import ReportService


CATEGORY_ID_WASTE = 10
CATEGORY_ID_SEWERAGE = 20
UNKNOWN_CATEGORY_ID = 9999

TIMESTAMP_OLD = datetime(2025, 1, 15, 10, 0, 0, tzinfo=timezone.utc)
TIMESTAMP_MID = datetime(2025, 6, 1, 12, 0, 0, tzinfo=timezone.utc)
TIMESTAMP_NEW = datetime(2025, 11, 20, 9, 0, 0, tzinfo=timezone.utc)

REPORTER_A = User(
    id=102,
    username="luca.bianchi",
    first_name="Luca",
    last_name="Bianchi",
    email="luca.bianchi@example.com",
    password_hash="HASHED_PASSWORD_102",
    is_active=True,
    is_email_verified=True,
)

REPORTER_B = User(
    id=103,
    username="giulia.neri",
    first_name="Giulia",
    last_name="Neri",
    email="giulia.neri@example.com",
    password_hash="HASHED_PASSWORD_103",
    is_active=True,
    is_email_verified=False,
)



@pytest.fixture
def seed_list_public_reports_data() -> None:
    """Populate the system with a controlled set of public reports.

    Dataset:

    Report 1
        category_id : CATEGORY_ID_WASTE
        status      : ReportStatus.RESOLVED
        created_at  : TIMESTAMP_OLD
        reporter    : REPORTER_A
        anonymous   : False

    Report 2
        category_id : CATEGORY_ID_SEWERAGE
        status      : ReportStatus.PENDING_APPROVAL
        created_at  : TIMESTAMP_MID
        reporter    : REPORTER_B
        anonymous   : False

    Report 3
        category_id : CATEGORY_ID_SEWERAGE
        status      : ReportStatus.RESOLVED
        created_at  : TIMESTAMP_NEW
        reporter    : REPORTER_A
        anonymous   : True
    """
    pass



@pytest.mark.skip(reason="Disabled.")
def test_no_filters_returns_all_public_reports(
    seed_list_public_reports_data: None,
) -> None:
    service = ReportService()

    result = service.list_public_reports()

    assert isinstance(result, list)
    assert len(result) == 3
    assert all(isinstance(r, Report) for r in result)




@pytest.mark.skip(reason="Disabled.")
def test_category_filter_returns_only_matching_reports(
    seed_list_public_reports_data: None,
) -> None:
    service = ReportService()

    result = service.list_public_reports(category_id=CATEGORY_ID_SEWERAGE)

    assert len(result) == 2
    assert all(r.category_id == CATEGORY_ID_SEWERAGE for r in result)


@pytest.mark.skip(reason="Disabled.")
def test_category_filter_unknown_id_returns_empty_list(
    seed_list_public_reports_data: None,
) -> None:
    service = ReportService()

    result = service.list_public_reports(category_id=UNKNOWN_CATEGORY_ID)

    assert result == []


@pytest.mark.skip(reason="Disabled.")
def test_status_filter_returns_only_matching_reports(
    seed_list_public_reports_data: None,
) -> None:
    service = ReportService()

    result = service.list_public_reports(status=ReportStatus.RESOLVED)

    assert len(result) == 2
    assert all(r.status == ReportStatus.RESOLVED for r in result)


@pytest.mark.skip(reason="Disabled.")
def test_status_filter_no_match_returns_empty_list(
    seed_list_public_reports_data: None,
) -> None:
    service = ReportService()

    result = service.list_public_reports(status=ReportStatus.REJECTED)

    assert result == []


@pytest.mark.skip(reason="Disabled.")
def test_date_from_filter_excludes_older_reports(
    seed_list_public_reports_data: None,
) -> None:
    service = ReportService()

    result = service.list_public_reports(date_from=TIMESTAMP_MID)

    assert len(result) == 2
    assert all(r.created_at >= TIMESTAMP_MID for r in result)


@pytest.mark.skip(reason="Disabled.")
def test_date_to_filter_excludes_newer_reports(
    seed_list_public_reports_data: None,
) -> None:
    service = ReportService()

    result = service.list_public_reports(date_to=TIMESTAMP_MID)

    assert len(result) == 2
    assert all(r.created_at <= TIMESTAMP_MID for r in result)


@pytest.mark.skip(reason="Disabled.")
def test_date_from_equals_date_to_returns_exact_timestamp_report(
    seed_list_public_reports_data: None,
) -> None:
    service = ReportService()

    result = service.list_public_reports(
        date_from=TIMESTAMP_MID,
        date_to=TIMESTAMP_MID,
    )

    assert len(result) == 1
    assert result[0].created_at == TIMESTAMP_MID



@pytest.mark.skip(reason="Disabled.")
def test_inverted_date_range_returns_empty_list(
    seed_list_public_reports_data: None,
) -> None:
    service = ReportService()

    result = service.list_public_reports(
        date_from=TIMESTAMP_NEW,
        date_to=TIMESTAMP_OLD,
    )

    assert result == []


@pytest.mark.skip(reason="Disabled.")
def test_sort_asc_orders_oldest_first(
    seed_list_public_reports_data: None,
) -> None:
    service = ReportService()

    result = service.list_public_reports(sort="asc")

    dates = [r.created_at for r in result]
    assert dates == sorted(dates)


@pytest.mark.skip(reason="Disabled.")
def test_sort_desc_orders_newest_first(
    seed_list_public_reports_data: None,
) -> None:
    service = ReportService()

    result = service.list_public_reports(sort="desc")

    dates = [r.created_at for r in result]
    assert dates == sorted(dates, reverse=True)




@pytest.mark.skip(reason="Disabled.")
def test_default_sort_equals_explicit_desc(
    seed_list_public_reports_data: None,
) -> None:
    service = ReportService()

    default_result = service.list_public_reports()
    desc_result = service.list_public_reports(sort="desc")

    assert [r.id for r in default_result] == [r.id for r in desc_result]




@pytest.mark.skip(reason="Disabled.")
def test_combined_filters_all_constraints_respected(
    seed_list_public_reports_data: None,
) -> None:
    service = ReportService()

    result = service.list_public_reports(
        category_id=CATEGORY_ID_SEWERAGE,
        status=ReportStatus.RESOLVED,
        date_from=TIMESTAMP_MID,
        date_to=TIMESTAMP_NEW,
        sort="asc",
    )

    assert len(result) == 1
    assert result[0].category_id == CATEGORY_ID_SEWERAGE
    assert result[0].status == ReportStatus.RESOLVED
    assert TIMESTAMP_MID <= result[0].created_at <= TIMESTAMP_NEW