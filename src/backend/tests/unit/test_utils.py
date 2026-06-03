import pytest

from datetime import datetime

from participium.core.utils import build_csv, parse_date, utcnow


pytestmark = pytest.mark.unit


class TestParseDateUnit:
    def test_none_returns_none(self):
        assert parse_date(None) is None

    def test_empty_string_returns_none(self):
        assert parse_date("") is None

    def test_valid_date_only_string(self):
        result = parse_date("2024-03-15")

        assert isinstance(result, datetime)
        assert result.year == 2024
        assert result.month == 3
        assert result.day == 15

    def test_valid_datetime_string(self):
        result = parse_date("2024-06-01T12:30:00")

        assert isinstance(result, datetime)
        assert result.hour == 12
        assert result.minute == 30

    def test_valid_datetime_with_microseconds(self):
        result = parse_date("2024-01-01T00:00:00.000000")

        assert isinstance(result, datetime)

    def test_invalid_string_raises_value_error(self):
        with pytest.raises(ValueError):
            parse_date("not-a-date")

    def test_partial_invalid_string_raises_value_error(self):
        with pytest.raises(ValueError):
            parse_date("2024-13-01")


class TestBuildCsvUnit:
    def test_empty_rows_produces_header_only(self):
        result = build_csv([], ["id", "name"])

        lines = result.strip().splitlines()

        assert len(lines) == 1
        assert "id" in lines[0]
        assert "name" in lines[0]

    def test_single_row(self):
        rows = [{"id": 1, "name": "Test"}]

        result = build_csv(rows, ["id", "name"])
        lines = result.strip().splitlines()

        assert len(lines) == 2
        assert "1" in lines[1]
        assert "Test" in lines[1]

    def test_multiple_rows(self):
        rows = [
            {"id": 1, "name": "A"},
            {"id": 2, "name": "B"},
        ]

        result = build_csv(rows, ["id", "name"])
        lines = result.strip().splitlines()

        assert len(lines) == 3

    def test_fieldnames_order_is_preserved(self):
        rows = [{"b": 2, "a": 1}]

        result = build_csv(rows, ["a", "b"])
        header = result.strip().splitlines()[0]

        assert header.index("a") < header.index("b")

    def test_returns_string(self):
        result = build_csv([], ["x"])

        assert isinstance(result, str)


class TestUtcnow:
    def test_returns_datetime(self):
        result = utcnow()

        assert isinstance(result, datetime)

    def test_returns_recent_time(self):
        before = utcnow()
        result = utcnow()
        after = utcnow()

        assert before <= result <= after