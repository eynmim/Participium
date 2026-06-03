import pytest

from participium.core.exceptions import NotFoundError, ValidationError
from tests.integration.conftest import make_category


pytestmark = pytest.mark.integration


class TestListCategories:
    def test_lists_all(self, category_service, db_session):
        make_category(db_session, "Roads")
        make_category(db_session, "Waste")

        result = category_service.list_categories()
        names = [category.name for category in result]

        assert "Roads" in names
        assert "Waste" in names

    def test_active_only_filter(self, category_service, db_session):
        make_category(db_session, "Active Cat", is_active=True)
        make_category(db_session, "Inactive Cat", is_active=False)

        result = category_service.list_categories(active_only=True)
        names = [category.name for category in result]

        assert "Active Cat" in names
        assert "Inactive Cat" not in names


class TestGetCategory:
    def test_returns_existing(self, category_service, db_session):
        category = make_category(db_session)

        result = category_service.get_category(category.id)

        assert result.id == category.id

    def test_missing_raises_not_found(self, category_service):
        with pytest.raises(NotFoundError):
            category_service.get_category(9999)


class TestCreateCategory:
    def test_creates_persisted_category(self, category_service):
        result = category_service.create_category("New Category")

        assert result.id is not None
        assert result.name == "New Category"
        assert result.is_active is True

        saved = category_service.get_category(result.id)

        assert saved.name == "New Category"
        assert saved.is_active is True

    def test_empty_name_raises(self, category_service):
        with pytest.raises(ValidationError):
            category_service.create_category("  ")

    def test_duplicate_name_raises(self, category_service):
        category_service.create_category("Unique")

        with pytest.raises(ValidationError, match="already exists"):
            category_service.create_category("Unique")


class TestUpdateCategory:
    def test_updates_name(self, category_service, db_session):
        category = make_category(db_session, "Old")

        updated = category_service.update_category(category.id, name="New")

        assert updated.name == "New"

    def test_deactivates_category(self, category_service, db_session):
        category = make_category(db_session, is_active=True)

        updated = category_service.update_category(category.id, is_active=False)

        assert updated.is_active is False

    def test_not_found_raises(self, category_service):
        with pytest.raises(NotFoundError):
            category_service.update_category(9999, name="X")

    def test_duplicate_name_raises(self, category_service, db_session):
        category = make_category(db_session, "Alpha")
        make_category(db_session, "Beta")

        with pytest.raises(ValidationError, match="already exists"):
            category_service.update_category(category.id, name="Beta")