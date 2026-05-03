from __future__ import annotations

from unittest.mock import Mock

import pytest

from participium.core.exceptions import ValidationError
from participium.models.enums import ReportStatus
from participium.models.user import User
from participium.services.report_service import ReportService


pytestmark = pytest.mark.whitebox


def _user(*, user_id: int = 1) -> User:
    return User(id=user_id)


def _category(*, category_id: int = 10, is_active: bool = True) -> Mock:
    category = Mock()
    category.id = category_id
    category.is_active = is_active
    return category


def _photo(*, filename: str | None = "photo.jpg", content_type: str = "image/jpeg") -> Mock:
    photo = Mock()
    photo.filename = filename
    photo.content_type = content_type
    return photo


@pytest.fixture
def report_service_bundle() -> dict[str, object]:
    session = Mock()
    report_repository = Mock()
    category_repository = Mock()
    storage_service = Mock()

    service = ReportService(
        session=session,
        report_repository=report_repository,
        category_repository=category_repository,
        storage_service=storage_service,
    )

    return {
        "service": service,
        "session": session,
        "report_repository": report_repository,
        "category_repository": category_repository,
        "storage_service": storage_service,
    }


def _valid_input() -> dict[str, object]:
    return {
        "reporter": _user(user_id=1),
        "category_id": 10,
        "title": "Broken street light",
        "description": "The street light is not working.",
        "latitude": "45.0703",
        "longitude": "7.6869",
        "photos": [_photo(filename="light.jpg")],
        "is_anonymous": False,
    }


# T1 — malformed category id → category conversion fails → ValidationError
def test_t1_malformed_category_id_raises_validation_error(
    report_service_bundle: dict[str, object],
) -> None:
    service = report_service_bundle["service"]
    category_repository = report_service_bundle["category_repository"]
    session = report_service_bundle["session"]

    data = _valid_input()
    data["category_id"] = "not-an-integer"

    with pytest.raises(ValidationError, match="A valid active category is required."):
        service.create_report(**data)

    category_repository.get_by_id.assert_not_called()
    session.commit.assert_not_called()


# T2 — inactive category → category validation fails → ValidationError
def test_t2_inactive_category_raises_validation_error(
    report_service_bundle: dict[str, object],
) -> None:
    service = report_service_bundle["service"]
    category_repository = report_service_bundle["category_repository"]
    session = report_service_bundle["session"]

    category_repository.get_by_id.return_value = _category(is_active=False)

    with pytest.raises(ValidationError, match="A valid active category is required."):
        service.create_report(**_valid_input())

    category_repository.get_by_id.assert_called_once_with(10)
    session.commit.assert_not_called()


# T3 — missing title → title/description validation fails → ValidationError
def test_t3_missing_title_raises_validation_error(
    report_service_bundle: dict[str, object],
) -> None:
    service = report_service_bundle["service"]
    category_repository = report_service_bundle["category_repository"]
    session = report_service_bundle["session"]

    category_repository.get_by_id.return_value = _category()

    data = _valid_input()
    data["title"] = ""

    with pytest.raises(ValidationError, match="Title and description are required."):
        service.create_report(**data)

    session.commit.assert_not_called()


# T4 — missing latitude → coordinate presence validation fails → ValidationError
def test_t4_missing_latitude_raises_validation_error(
    report_service_bundle: dict[str, object],
) -> None:
    service = report_service_bundle["service"]
    category_repository = report_service_bundle["category_repository"]
    session = report_service_bundle["session"]

    category_repository.get_by_id.return_value = _category()

    data = _valid_input()
    data["latitude"] = None

    with pytest.raises(ValidationError, match="Latitude and longitude are required."):
        service.create_report(**data)

    session.commit.assert_not_called()


# T5 — invalid coordinate value → coordinate conversion fails → ValidationError
def test_t5_invalid_coordinate_value_raises_validation_error(
    report_service_bundle: dict[str, object],
) -> None:
    service = report_service_bundle["service"]
    category_repository = report_service_bundle["category_repository"]
    session = report_service_bundle["session"]

    category_repository.get_by_id.return_value = _category()

    data = _valid_input()
    data["latitude"] = "not-a-number"

    with pytest.raises(ValidationError, match="Latitude and longitude must be valid numbers."):
        service.create_report(**data)

    session.commit.assert_not_called()


# T6 — no valid photos → photo filtering produces empty list → ValidationError
def test_t6_no_valid_photos_raises_validation_error(
    report_service_bundle: dict[str, object],
) -> None:
    service = report_service_bundle["service"]
    category_repository = report_service_bundle["category_repository"]
    session = report_service_bundle["session"]

    category_repository.get_by_id.return_value = _category()

    data = _valid_input()
    data["photos"] = [_photo(filename=""), None]

    with pytest.raises(ValidationError, match="At least one photo is required."):
        service.create_report(**data)

    session.commit.assert_not_called()


# T7 — more than 3 valid photos → maximum photo-count validation fails → ValidationError
def test_t7_more_than_three_valid_photos_raises_validation_error(
    report_service_bundle: dict[str, object],
) -> None:
    service = report_service_bundle["service"]
    category_repository = report_service_bundle["category_repository"]
    session = report_service_bundle["session"]

    category_repository.get_by_id.return_value = _category()

    data = _valid_input()
    data["photos"] = [
        _photo(filename="1.jpg"),
        _photo(filename="2.jpg"),
        _photo(filename="3.jpg"),
        _photo(filename="4.jpg"),
    ]

    with pytest.raises(ValidationError, match="A report can contain at most 3 photos."):
        service.create_report(**data)

    session.commit.assert_not_called()


# T8 — valid input with 1 photo → loop executes once → report is created and committed
def test_t8_valid_report_with_one_photo_is_created_and_committed(
    report_service_bundle: dict[str, object],
) -> None:
    service = report_service_bundle["service"]
    session = report_service_bundle["session"]
    report_repository = report_service_bundle["report_repository"]
    category_repository = report_service_bundle["category_repository"]
    storage_service = report_service_bundle["storage_service"]

    category_repository.get_by_id.return_value = _category(category_id=10)
    storage_service.save.return_value = "stored/path/1.jpg"

    created_report = Mock()
    created_report.id = 99
    created_report.status = ReportStatus.PENDING_APPROVAL

    def assign_report_id(report):
        report.id = 99

    report_repository.add.side_effect = assign_report_id
    service.get_report = Mock(return_value=created_report)

    data = _valid_input()
    data["photos"] = [_photo(filename="1.jpg")]
    data["title"] = "  Broken street light  "
    data["description"] = "  The street light is not working.  "

    result = service.create_report(**data)

    assert result is created_report

    category_repository.get_by_id.assert_called_once_with(10)
    report_repository.add.assert_called_once()
    session.flush.assert_called_once_with()
    storage_service.save.assert_called_once()
    report_repository.add_photo.assert_called_once()
    report_repository.add_status_entry.assert_called_once()
    session.commit.assert_called_once_with()
    service.get_report.assert_called_once_with(99)

    added_report = report_repository.add.call_args.args[0]
    assert added_report.title == "Broken street light"
    assert added_report.description == "The street light is not working."
    assert added_report.latitude == 45.0703
    assert added_report.longitude == 7.6869
    assert added_report.status == ReportStatus.PENDING_APPROVAL
    assert added_report.reporter_id == 1
    assert added_report.category_id == 10
    assert added_report.is_anonymous is False


# T9 — valid input with 2 photos → loop executes multiple times → report is created and committed
def test_t9_valid_report_with_multiple_photos_executes_loop_multiple_times(
    report_service_bundle: dict[str, object],
) -> None:
    service = report_service_bundle["service"]
    session = report_service_bundle["session"]
    report_repository = report_service_bundle["report_repository"]
    category_repository = report_service_bundle["category_repository"]
    storage_service = report_service_bundle["storage_service"]

    category_repository.get_by_id.return_value = _category(category_id=10)
    storage_service.save.side_effect = [
        "stored/path/1.jpg",
        "stored/path/2.jpg",
    ]

    created_report = Mock()
    created_report.id = 100
    created_report.status = ReportStatus.PENDING_APPROVAL

    def assign_report_id(report):
        report.id = 100

    report_repository.add.side_effect = assign_report_id
    service.get_report = Mock(return_value=created_report)

    data = _valid_input()
    data["photos"] = [
        _photo(filename="1.jpg"),
        _photo(filename="2.jpg"),
    ]
    data["is_anonymous"] = True

    result = service.create_report(**data)

    assert result is created_report

    category_repository.get_by_id.assert_called_once_with(10)
    report_repository.add.assert_called_once()
    session.flush.assert_called_once_with()
    assert storage_service.save.call_count == 2
    assert report_repository.add_photo.call_count == 2
    report_repository.add_status_entry.assert_called_once()
    session.commit.assert_called_once_with()
    service.get_report.assert_called_once_with(100)

    added_report = report_repository.add.call_args.args[0]
    assert added_report.is_anonymous is True
    assert added_report.status == ReportStatus.PENDING_APPROVAL