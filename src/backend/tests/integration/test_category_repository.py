from __future__ import annotations

import pytest

from participium.models.category import Category
from tests.integration.conftest import make_category


pytestmark = pytest.mark.integration


# ---------------------------------------------------------------------------
# add()
# ---------------------------------------------------------------------------

class TestAdd:
    def test_persists_category_and_assigns_id(self, category_repo, db_session):
        category = Category(name="Roads", is_active=True)

        result = category_repo.add(category)
        db_session.commit()

        assert result is category
        assert category.id is not None

    def test_added_category_is_retrievable(self, category_repo, db_session):
        category_repo.add(Category(name="Waste", is_active=True))
        db_session.commit()

        retrieved = category_repo.get_by_name("Waste")
        assert retrieved is not None
        assert retrieved.name == "Waste"


# ---------------------------------------------------------------------------
# get_by_id()
# ---------------------------------------------------------------------------

class TestGetById:
    def test_returns_category_when_present(self, category_repo, db_session):
        seeded = make_category(db_session, "Sewerage")

        result = category_repo.get_by_id(seeded.id)

        assert result is not None
        assert result.id == seeded.id
        assert result.name == "Sewerage"

    def test_returns_none_when_id_does_not_exist(self, category_repo):
        result = category_repo.get_by_id(999_999)

        assert result is None


# ---------------------------------------------------------------------------
# get_by_name()
# ---------------------------------------------------------------------------

class TestGetByName:
    def test_returns_category_when_name_matches(self, category_repo, db_session):
        make_category(db_session, "Public Lighting")

        result = category_repo.get_by_name("Public Lighting")

        assert result is not None
        assert result.name == "Public Lighting"

    def test_returns_none_when_name_does_not_exist(self, category_repo):
        result = category_repo.get_by_name("Nonexistent Category Name")

        assert result is None

    def test_name_match_is_exact_and_case_sensitive(self, category_repo, db_session):
        make_category(db_session, "Parks")

        assert category_repo.get_by_name("parks") is None
        assert category_repo.get_by_name("Parks") is not None


# ---------------------------------------------------------------------------
# list_all()
# ---------------------------------------------------------------------------

class TestListAll:
    def test_returns_empty_list_when_no_categories(self, category_repo):
        result = category_repo.list_all()

        assert result == []

    def test_returns_every_category_by_default(self, category_repo, db_session):
        make_category(db_session, "Roads", is_active=True)
        make_category(db_session, "Waste", is_active=False)
        make_category(db_session, "Parks", is_active=True)

        result = category_repo.list_all()

        assert len(result) == 3
        names = {category.name for category in result}
        assert names == {"Roads", "Waste", "Parks"}

    def test_active_only_filters_inactive(self, category_repo, db_session):
        make_category(db_session, "Active One", is_active=True)
        make_category(db_session, "Inactive One", is_active=False)
        make_category(db_session, "Active Two", is_active=True)

        result = category_repo.list_all(active_only=True)

        assert len(result) == 2
        assert all(category.is_active for category in result)
        assert {c.name for c in result} == {"Active One", "Active Two"}

    def test_results_are_ordered_by_name_ascending(self, category_repo, db_session):
        # Insert deliberately out of alphabetical order.
        make_category(db_session, "Zebra")
        make_category(db_session, "Alpha")
        make_category(db_session, "Mango")

        result = category_repo.list_all()

        names = [category.name for category in result]
        assert names == sorted(names)
        assert names == ["Alpha", "Mango", "Zebra"]
