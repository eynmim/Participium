from unittest.mock import MagicMock

import pytest

from participium.core.exceptions import NotFoundError, ValidationError
from participium.models.category import Category
from participium.services.category_service import CategoryService


pytestmark = pytest.mark.unit


@pytest.fixture
def bundle():
    session = MagicMock()
    repo = MagicMock()
    service = CategoryService(session=session, category_repository=repo)
    return {"service": service, "session": session, "repo": repo}


def _make_category(id=1, name="Roads", is_active=True):
    category = MagicMock(spec=Category)
    category.id = id
    category.name = name
    category.is_active = is_active
    return category


class TestListCategories:
    def test_delegates_to_repo(self, bundle):
        cats = [_make_category()]
        bundle["repo"].list_all.return_value = cats

        result = bundle["service"].list_categories(active_only=True)

        bundle["repo"].list_all.assert_called_once_with(active_only=True)
        assert result == cats


class TestGetCategory:
    def test_returns_category(self, bundle):
        cat = _make_category()
        bundle["repo"].get_by_id.return_value = cat

        result = bundle["service"].get_category(1)

        assert result is cat

    def test_missing_raises_not_found(self, bundle):
        bundle["repo"].get_by_id.return_value = None

        with pytest.raises(NotFoundError):
            bundle["service"].get_category(999)


class TestCreateCategory:
    def test_creates_and_commits(self, bundle):
        bundle["repo"].get_by_name.return_value = None
        cat = _make_category(name="Waste")
        bundle["repo"].add.return_value = cat

        result = bundle["service"].create_category("Waste")

        bundle["repo"].add.assert_called_once()
        bundle["session"].commit.assert_called_once()
        assert result is cat

    def test_empty_name_raises(self, bundle):
        with pytest.raises(ValidationError, match="required"):
            bundle["service"].create_category("   ")

    def test_blank_name_raises(self, bundle):
        with pytest.raises(ValidationError):
            bundle["service"].create_category("")

    def test_duplicate_name_raises(self, bundle):
        bundle["repo"].get_by_name.return_value = _make_category(name="Roads")

        with pytest.raises(ValidationError, match="already exists"):
            bundle["service"].create_category("Roads")


class TestUpdateCategory:
    def test_updates_name(self, bundle):
        cat = _make_category(name="Old")
        bundle["repo"].get_by_id.return_value = cat
        bundle["repo"].get_by_name.return_value = None

        result = bundle["service"].update_category(1, name="New")

        assert result is cat
        assert cat.name == "New"
        bundle["session"].commit.assert_called_once()

    def test_duplicate_name_raises(self, bundle):
        cat = _make_category(id=1, name="Roads")
        other = _make_category(id=2, name="Waste")
        bundle["repo"].get_by_id.return_value = cat
        bundle["repo"].get_by_name.return_value = other

        with pytest.raises(ValidationError, match="already exists"):
            bundle["service"].update_category(1, name="Waste")

    def test_same_name_no_conflict(self, bundle):
        cat = _make_category(id=1, name="Roads")
        bundle["repo"].get_by_id.return_value = cat
        bundle["repo"].get_by_name.return_value = cat

        result = bundle["service"].update_category(1, name="Roads")

        assert result is cat
        assert cat.name == "Roads"
        bundle["session"].commit.assert_called_once()

    def test_updates_is_active(self, bundle):
        cat = _make_category(is_active=True)
        bundle["repo"].get_by_id.return_value = cat

        result = bundle["service"].update_category(1, is_active=False)

        assert result is cat
        assert cat.is_active is False
        bundle["session"].commit.assert_called_once()

    def test_not_found_raises(self, bundle):
        bundle["repo"].get_by_id.return_value = None

        with pytest.raises(NotFoundError):
            bundle["service"].update_category(999, name="X")