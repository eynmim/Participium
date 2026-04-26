from __future__ import annotations

from datetime import datetime, timedelta
import pytest

from participium.core.utils import parse_date

# ---------------------------------------------------------------------------
# Valid inputs
# ---------------------------------------------------------------------------

@pytest.mark.skip(reason="Disabled.")
def test_parse_date_none_returns_none() -> None:
    # None is explicitly allowed and must return None
    result = parse_date(None)
    assert result is None

@pytest.mark.skip(reason="Disabled.")
def test_parse_date_empty_string_returns_none() -> None:
    # also empty string is not "non-empty", so it must return None
    result = parse_date("")
    assert result is None

@pytest.mark.skip(reason="Disabled.")
def test_parse_date_basic_iso8601_datetime() -> None:
    # valid format must return a datetime instance
    result = parse_date("2026-04-21T14:30:00")
    assert isinstance(result, datetime)
    assert result.year == 2026
    assert result.month == 4
    assert result.day == 21
    assert result.hour == 14
    assert result.minute == 30
    assert result.second == 0

@pytest.mark.skip(reason="Disabled.")
def test_parse_date_iso8601_with_microseconds() -> None:
    # a valid ISO-8601 format can also contain microseconds
    result = parse_date("2026-04-21T14:30:00.123456")
    assert isinstance(result, datetime)
    assert result.year == 2026
    assert result.month == 4
    assert result.day == 21
    assert result.microsecond == 123456

@pytest.mark.skip(reason="Disabled.")
def test_parse_date_iso8601_with_utc_offset() -> None:
    # a valid ISO-8601 format can also contain an UTC offset
    result = parse_date("2026-04-21T14:30:00+02:00")
    assert isinstance(result, datetime)
    assert result.year == 2026
    assert result.month == 4
    assert result.day == 21
    assert result.hour == 14
    assert result.tzinfo is not None # timezone information
    assert result.utcoffset() == timedelta(hours=2)

@pytest.mark.skip(reason="Disabled.")
def test_parse_date_iso8601_with_z_suffix() -> None:
    # python does not understand "Z" (only +00:00)
    result = parse_date("2026-04-21T14:30:00Z")
    assert isinstance(result, datetime)
    assert result.tzinfo is not None # timezone information
    assert result.utcoffset() == timedelta(0)

@pytest.mark.skip(reason="Disabled.")
def test_parse_date_boundary_min_datetime() -> None:
    # Lower boundary: the earliest representable ISO-8601 datetime
    result = parse_date("0001-01-01T00:00:00")
    assert isinstance(result, datetime)
    assert result.year == 1
    assert result.month == 1
    assert result.day == 1

@pytest.mark.skip(reason="Disabled.")
def test_parse_date_boundary_max_datetime() -> None:
    # Upper boundary: near the maximum python datetime value
    result = parse_date("9999-12-31T23:59:59")
    assert isinstance(result, datetime)
    assert result.year == 9999
    assert result.month == 12
    assert result.day == 31

# ---------------------------------------------------------------------------
# Invalid inputs — must raise ValueError
# ---------------------------------------------------------------------------

@pytest.mark.skip(reason="Disabled.")
def test_parse_date_random_string_raises() -> None:
    with pytest.raises(ValueError):
        parse_date("not-a-date")

@pytest.mark.skip(reason="Disabled.")
def test_parse_date_wrong_date_format_raises() -> None:
    # Day/Month/Year slash-separated is not ISO-8601
    with pytest.raises(ValueError):
        parse_date("21/04/2026")

@pytest.mark.skip(reason="Disabled.")
def test_parse_date_whitespace_only_raises() -> None:
    # Non-empty but contains no valid datetime information
    with pytest.raises(ValueError):
        parse_date("   ")

@pytest.mark.skip(reason="Disabled.")
def test_parse_date_date_only_no_time_raises() -> None:
    # the signature specifies a *datetime* string, only the date is not a datetime
    with pytest.raises(ValueError):
        parse_date("2026-04-21")

@pytest.mark.skip(reason="Disabled.")
def test_parse_date_time_only_raises() -> None:
    # also time without a date component is not a valid ISO-8601 datetime
    with pytest.raises(ValueError):
        parse_date("14:30:00")

@pytest.mark.skip(reason="Disabled.")
def test_parse_date_out_of_range_month_raises() -> None:
    # not a valid month
    with pytest.raises(ValueError):
        parse_date("2026-13-01T00:00:00")

@pytest.mark.skip(reason="Disabled.")
def test_parse_date_out_of_range_day_raises() -> None:
    # not a valid day 
    with pytest.raises(ValueError):
        parse_date("2026-01-32T00:00:00")
