from __future__ import annotations

import pytest

from werkzeug.datastructures import FileStorage

from participium.core.exceptions import ValidationError
from participium.models.enums import ReportStatus, Role
from participium.models.report import Report
from participium.models.user import User
from participium.services.report_service import ReportService

# ---------------------------------------------------------------------------
# Shared test data
# ---------------------------------------------------------------------------

CITIZEN = User(
    id=1,
    username="mario.verdi",
    first_name="Mario",
    last_name="Verdi",
    email="mario.verdi@example.com",
    password_hash="HASHED_PASSWORD_1",
    role=Role.CITIZEN,
    is_active=True,
    is_email_verified=True,
)

VALID_CATEGORY_ID = 10       # active category that must exist in the fixture
INACTIVE_CATEGORY_ID = 20    # category that exists but is marked inactive
UNKNOWN_CATEGORY_ID = 99999  # category that does not exist at all

VALID_TITLE = "Broken streetlight"
VALID_DESCRIPTION = "The streetlight at the corner has been out for a week."
VALID_LATITUDE = 45.4654
VALID_LONGITUDE = 9.1859

# placeholder FileStorage instances 
PHOTO_A: FileStorage  # valid photo with filename "photo_a.jpg"
PHOTO_B: FileStorage  # valid photo with filename "photo_b.jpg"
PHOTO_C: FileStorage  # valid photo with filename "photo_c.jpg"
PHOTO_D: FileStorage  # valid photo with filename "photo_d.jpg"
PHOTO_NO_FILENAME: FileStorage  # FileStorage with filename=None or ""

@pytest.fixture
def seed_create_report_data() -> None:
    # dataset:
    # - `CITIZEN` user persisted and email-verified
    # - Category with id=`VALID_CATEGORY_ID`, active=True
    # - Category with id=`INACTIVE_CATEGORY_ID`, active=False
    # - No category with id=`UNKNOWN_CATEGORY_ID`
    pass

# ---------------------------------------------------------------------------
# Success cases
# ---------------------------------------------------------------------------

@pytest.mark.skip(reason="Disabled.")
def test_create_report_success_basic(seed_create_report_data: None) -> None:
    # one valid photo, non-anonymous submission
    service = ReportService()
    report = service.create_report(
        reporter=CITIZEN,
        category_id=VALID_CATEGORY_ID,
        title=VALID_TITLE,
        description=VALID_DESCRIPTION,
        latitude=VALID_LATITUDE,
        longitude=VALID_LONGITUDE,
        photos=[PHOTO_A],
        is_anonymous=False,
    )
    assert isinstance(report, Report)
    assert report.id is not None
    assert report.title == VALID_TITLE
    assert report.description == VALID_DESCRIPTION
    assert report.latitude == VALID_LATITUDE
    assert report.longitude == VALID_LONGITUDE
    assert report.reporter_id == CITIZEN.id
    assert report.category_id == VALID_CATEGORY_ID
    assert report.status == ReportStatus.PENDING_APPROVAL
    assert report.is_anonymous is False

@pytest.mark.skip(reason="Disabled.")
def test_create_report_success_anonymous(seed_create_report_data: None) -> None:
    service = ReportService()
    report = service.create_report(
        reporter=CITIZEN,
        category_id=VALID_CATEGORY_ID,
        title=VALID_TITLE,
        description=VALID_DESCRIPTION,
        latitude=VALID_LATITUDE,
        longitude=VALID_LONGITUDE,
        photos=[PHOTO_A],
        is_anonymous=True,
    )
    assert isinstance(report, Report)
    assert report.is_anonymous is True

@pytest.mark.skip(reason="Disabled.")
def test_create_report_success_string_coordinates(seed_create_report_data: None) -> None:
    # latitude and longitude can arrive as numeric strings from form data
    service = ReportService()
    report = service.create_report(
        reporter=CITIZEN,
        category_id=VALID_CATEGORY_ID,
        title=VALID_TITLE,
        description=VALID_DESCRIPTION,
        latitude="45.4654",
        longitude="9.1859",
        photos=[PHOTO_A],
    )
    assert isinstance(report, Report)
    assert report.latitude == pytest.approx(45.4654)
    assert report.longitude == pytest.approx(9.1859)

@pytest.mark.skip(reason="Disabled.")
def test_create_report_success_string_category_id(seed_create_report_data: None) -> None:
    # category_id can arrive as a numeric string from form data
    service = ReportService()
    report = service.create_report(
        reporter=CITIZEN,
        category_id=str(VALID_CATEGORY_ID),
        title=VALID_TITLE,
        description=VALID_DESCRIPTION,
        latitude=VALID_LATITUDE,
        longitude=VALID_LONGITUDE,
        photos=[PHOTO_A],
    )
    assert isinstance(report, Report)
    assert report.category_id == VALID_CATEGORY_ID

@pytest.mark.skip(reason="Disabled.")
def test_create_report_success_three_photos(seed_create_report_data: None) -> None:
    # Boundary: exactly 3 photos is the maximum allowed
    service = ReportService()
    report = service.create_report(
        reporter=CITIZEN,
        category_id=VALID_CATEGORY_ID,
        title=VALID_TITLE,
        description=VALID_DESCRIPTION,
        latitude=VALID_LATITUDE,
        longitude=VALID_LONGITUDE,
        photos=[PHOTO_A, PHOTO_B, PHOTO_C],
    )
    assert isinstance(report, Report)
    assert len(report.photos) == 3

# ---------------------------------------------------------------------------
# Category validation errors
# ---------------------------------------------------------------------------

@pytest.mark.skip(reason="Disabled.")
def test_create_report_missing_category_id(seed_create_report_data: None) -> None:
    service = ReportService()
    with pytest.raises(ValidationError):
        service.create_report(
            reporter=CITIZEN,
            category_id=None, # missing category
            title=VALID_TITLE,
            description=VALID_DESCRIPTION,
            latitude=VALID_LATITUDE,
            longitude=VALID_LONGITUDE,
            photos=[PHOTO_A],
        )

@pytest.mark.skip(reason="Disabled.")
def test_create_report_malformed_category_id(seed_create_report_data: None) -> None:
    # non-numeric string that can't resolve to a category
    service = ReportService()
    with pytest.raises(ValidationError):
        service.create_report(
            reporter=CITIZEN,
            category_id="not-an-id", 
            title=VALID_TITLE, 
            description=VALID_DESCRIPTION,
            latitude=VALID_LATITUDE,
            longitude=VALID_LONGITUDE,
            photos=[PHOTO_A],
        )

@pytest.mark.skip(reason="Disabled.")
def test_create_report_unknown_category_id(seed_create_report_data: None) -> None:
    service = ReportService()
    with pytest.raises(ValidationError):
        service.create_report(
            reporter=CITIZEN,
            category_id=UNKNOWN_CATEGORY_ID, # unknown
            title=VALID_TITLE,
            description=VALID_DESCRIPTION,
            latitude=VALID_LATITUDE,
            longitude=VALID_LONGITUDE,
            photos=[PHOTO_A],
        )

@pytest.mark.skip(reason="Disabled.")
def test_create_report_inactive_category(seed_create_report_data: None) -> None:
    service = ReportService()
    with pytest.raises(ValidationError):
        service.create_report(
            reporter=CITIZEN,
            category_id=INACTIVE_CATEGORY_ID, # inactive
            title=VALID_TITLE,
            description=VALID_DESCRIPTION,
            latitude=VALID_LATITUDE,
            longitude=VALID_LONGITUDE,
            photos=[PHOTO_A],
        )

# ---------------------------------------------------------------------------
# Title / description validation errors
# ---------------------------------------------------------------------------

@pytest.mark.skip(reason="Disabled.")
def test_create_report_missing_title(seed_create_report_data: None) -> None:
    service = ReportService()
    with pytest.raises(ValidationError):
        service.create_report(
            reporter=CITIZEN,
            category_id=VALID_CATEGORY_ID,
            title=None,
            description=VALID_DESCRIPTION,
            latitude=VALID_LATITUDE,
            longitude=VALID_LONGITUDE,
            photos=[PHOTO_A],
        )

@pytest.mark.skip(reason="Disabled.")
def test_create_report_missing_description(seed_create_report_data: None) -> None:
    service = ReportService()
    with pytest.raises(ValidationError):
        service.create_report(
            reporter=CITIZEN,
            category_id=VALID_CATEGORY_ID,
            title=VALID_TITLE,
            description=None,
            latitude=VALID_LATITUDE,
            longitude=VALID_LONGITUDE,
            photos=[PHOTO_A],
        )

@pytest.mark.skip(reason="Disabled.")
def test_create_report_empty_title(seed_create_report_data: None) -> None:
    # Empty string is also considered missing
    service = ReportService()
    with pytest.raises(ValidationError):
        service.create_report(
            reporter=CITIZEN,
            category_id=VALID_CATEGORY_ID,
            title="",
            description=VALID_DESCRIPTION,
            latitude=VALID_LATITUDE,
            longitude=VALID_LONGITUDE,
            photos=[PHOTO_A],
        )

@pytest.mark.skip(reason="Disabled.")
def test_create_report_empty_description(seed_create_report_data: None) -> None:
    # Empty string is also considered missing
    service = ReportService()
    with pytest.raises(ValidationError):
        service.create_report(
            reporter=CITIZEN,
            category_id=VALID_CATEGORY_ID,
            title=VALID_TITLE,
            description="",
            latitude=VALID_LATITUDE,
            longitude=VALID_LONGITUDE,
            photos=[PHOTO_A],
        )

# ---------------------------------------------------------------------------
# Coordinate validation errors
# ---------------------------------------------------------------------------
@pytest.mark.skip(reason="Disabled.")
def test_create_report_missing_latitude(seed_create_report_data: None) -> None:
    service = ReportService()
    with pytest.raises(ValidationError):
        service.create_report(
            reporter=CITIZEN,
            category_id=VALID_CATEGORY_ID,
            title=VALID_TITLE,
            description=VALID_DESCRIPTION,
            latitude=None, # missing
            longitude=VALID_LONGITUDE,
            photos=[PHOTO_A],
        )

@pytest.mark.skip(reason="Disabled.")
def test_create_report_missing_longitude(seed_create_report_data: None) -> None:
    service = ReportService()
    with pytest.raises(ValidationError):
        service.create_report(
            reporter=CITIZEN,
            category_id=VALID_CATEGORY_ID,
            title=VALID_TITLE,
            description=VALID_DESCRIPTION,
            latitude=VALID_LATITUDE,
            longitude=None, # missing
            photos=[PHOTO_A],
        )

@pytest.mark.skip(reason="Disabled.")
def test_create_report_non_numeric_latitude(seed_create_report_data: None) -> None:
    service = ReportService()
    with pytest.raises(ValidationError):
        service.create_report(
            reporter=CITIZEN,
            category_id=VALID_CATEGORY_ID,
            title=VALID_TITLE,
            description=VALID_DESCRIPTION,
            latitude="not-a-number",
            longitude=VALID_LONGITUDE,
            photos=[PHOTO_A],
        )

@pytest.mark.skip(reason="Disabled.")
def test_create_report_non_numeric_longitude(seed_create_report_data: None) -> None:
    service = ReportService()
    with pytest.raises(ValidationError):
        service.create_report(
            reporter=CITIZEN,
            category_id=VALID_CATEGORY_ID,
            title=VALID_TITLE,
            description=VALID_DESCRIPTION,
            latitude=VALID_LATITUDE,
            longitude="not-a-number",
            photos=[PHOTO_A],
        )

# ---------------------------------------------------------------------------
# Photo validation errors
# ---------------------------------------------------------------------------

@pytest.mark.skip(reason="Disabled.")
def test_create_report_no_photos(seed_create_report_data: None) -> None:
    service = ReportService()
    with pytest.raises(ValidationError):
        service.create_report(
            reporter=CITIZEN,
            category_id=VALID_CATEGORY_ID,
            title=VALID_TITLE,
            description=VALID_DESCRIPTION,
            latitude=VALID_LATITUDE,
            longitude=VALID_LONGITUDE,
            photos=[], # no photos
        )

@pytest.mark.skip(reason="Disabled.")
def test_create_report_photos_without_filename(seed_create_report_data: None) -> None:
    # A FileStorage entry with no filename does not count as a valid photo
    service = ReportService()
    with pytest.raises(ValidationError):
        service.create_report(
            reporter=CITIZEN,
            category_id=VALID_CATEGORY_ID,
            title=VALID_TITLE,
            description=VALID_DESCRIPTION,
            latitude=VALID_LATITUDE,
            longitude=VALID_LONGITUDE,
            photos=[PHOTO_NO_FILENAME],
        )

@pytest.mark.skip(reason="Disabled.")
def test_create_report_too_many_photos(seed_create_report_data: None) -> None:
    # Boundary: 4 photos exceeds the maximum of 3
    service = ReportService()
    with pytest.raises(ValidationError):
        service.create_report(
            reporter=CITIZEN,
            category_id=VALID_CATEGORY_ID,
            title=VALID_TITLE,
            description=VALID_DESCRIPTION,
            latitude=VALID_LATITUDE,
            longitude=VALID_LONGITUDE,
            photos=[PHOTO_A, PHOTO_B, PHOTO_C, PHOTO_D],
        )
