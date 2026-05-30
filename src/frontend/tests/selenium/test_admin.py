"""Selenium acceptance tests for administrator workflows.

Covers:
- UC-13: View private statistics
- UC-14: Manage categories and configuration
"""

from __future__ import annotations

import uuid

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from conftest import (
    ADMIN_EMAIL,
    ADMIN_PASSWORD,
    BASE_URL,
    CITIZEN_EMAIL,
    CITIZEN_PASSWORD,
    clear_and_type,
    click_when_ready,
    dom_id_suffix,
    login,
    select_by_visible_text,
    set_checkbox,
    wait_row_with_text,
    wait_visible,
)


ADMIN_USER_ROW_PREFIX = "admin-user-row-"
ADMIN_CATEGORY_ROW_PREFIX = "admin-category-row-"


def unique_label(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


def wait_text_contains(driver, element_id, expected_text, timeout=10):
    return WebDriverWait(driver, timeout).until(
        lambda drv: expected_text in drv.find_element(By.ID, element_id).text,
        message=f"Element '{element_id}' did not contain text '{expected_text}'.",
    )


def go_to_admin_page(driver):
    login(driver, ADMIN_EMAIL, ADMIN_PASSWORD)
    driver.get(BASE_URL + "/admin")

    wait_visible(driver, "admin-page")
    wait_visible(driver, "admin-users-table-body")
    wait_visible(driver, "admin-categories-table-body")
    wait_visible(driver, "admin-stats-grid")


def create_category_through_admin_ui(driver, category_name: str):
    clear_and_type(wait_visible(driver, "admin-new-category-name"), category_name)
    click_when_ready(driver, "admin-new-category-submit")

    wait_text_contains(driver, "admin-success", "Category created.")
    return wait_row_with_text(driver, ADMIN_CATEGORY_ROW_PREFIX, category_name)


def create_operator_through_admin_ui(driver, username: str, email: str, category_name: str):
    clear_and_type(wait_visible(driver, "admin-new-user-username"), username)
    clear_and_type(driver.find_element(By.ID, "admin-new-user-first-name"), "Selenium")
    clear_and_type(driver.find_element(By.ID, "admin-new-user-last-name"), "Operator")
    clear_and_type(driver.find_element(By.ID, "admin-new-user-email"), email)
    clear_and_type(driver.find_element(By.ID, "admin-new-user-password"), "Operator123!")

    select_by_visible_text(driver.find_element(By.ID, "admin-new-user-role"), "Operator")
    select_by_visible_text(driver.find_element(By.ID, "admin-new-user-category"), category_name)

    set_checkbox(driver.find_element(By.ID, "admin-new-user-active"), True)
    set_checkbox(driver.find_element(By.ID, "admin-new-user-email-notifications"), True)

    click_when_ready(driver, "admin-new-user-submit")

    wait_text_contains(driver, "admin-success", "User created.")
    return wait_row_with_text(driver, ADMIN_USER_ROW_PREFIX, email)


@pytest.mark.e2e
def test_uc13_admin_can_view_private_statistics(driver):
    go_to_admin_page(driver)

    assert wait_visible(driver, "admin-title").text == "Admin panel"
    assert wait_visible(driver, "admin-statistics-title").text == "Statistics"

    expected_metric_ids = [
        "admin-metric-item-reports-by-status",
        "admin-metric-item-reports-by-type",
        "admin-metric-item-reports-by-reporter",
        "admin-metric-item-top-1-percent-by-type",
        "admin-metric-item-top-5-percent-by-type",
    ]

    for metric_id in expected_metric_ids:
        metric = wait_visible(driver, metric_id)
        assert metric.text.strip(), (
            f"Expected admin metric '{metric_id}' to contain visible values."
        )


@pytest.mark.e2e
def test_uc14_admin_can_create_and_edit_category(driver):
    go_to_admin_page(driver)

    category_name = unique_label("Selenium Category")
    category_row = create_category_through_admin_ui(driver, category_name)
    category_id = dom_id_suffix(category_row, ADMIN_CATEGORY_ROW_PREFIX)

    renamed_category = f"{category_name} Updated"

    name_input_id = f"admin-category-name-{category_id}"
    active_input_id = f"admin-category-active-{category_id}"
    save_button_id = f"admin-category-save-{category_id}"

    clear_and_type(wait_visible(driver, name_input_id), renamed_category)
    set_checkbox(driver.find_element(By.ID, active_input_id), True)
    click_when_ready(driver, save_button_id)

    wait_text_contains(driver, "admin-success", f"Category #{category_id} updated.")

    updated_row = wait_row_with_text(driver, ADMIN_CATEGORY_ROW_PREFIX, renamed_category)

    assert dom_id_suffix(updated_row, ADMIN_CATEGORY_ROW_PREFIX) == category_id
    assert driver.find_element(By.ID, active_input_id).is_selected() is True


@pytest.mark.e2e
def test_uc14_admin_can_create_operator_and_update_access_settings(driver):
    go_to_admin_page(driver)

    category_name = unique_label("Selenium Operator Category")
    category_row = create_category_through_admin_ui(driver, category_name)
    category_id = dom_id_suffix(category_row, ADMIN_CATEGORY_ROW_PREFIX)

    suffix = uuid.uuid4().hex[:8]
    username = f"selenium_operator_{suffix}"
    email = f"selenium_operator_{suffix}@example.com"

    user_row = create_operator_through_admin_ui(
        driver,
        username=username,
        email=email,
        category_name=category_name,
    )
    user_id = dom_id_suffix(user_row, ADMIN_USER_ROW_PREFIX)

    first_name_id = f"admin-user-first-name-{user_id}"
    last_name_id = f"admin-user-last-name-{user_id}"
    email_input_id = f"admin-user-email-{user_id}"
    role_id = f"admin-user-role-{user_id}"
    category_select_id = f"admin-user-category-{user_id}"
    active_id = f"admin-user-status-{user_id}"
    notifications_id = f"admin-user-email-notifications-{user_id}"
    save_id = f"admin-user-save-{user_id}"

    clear_and_type(wait_visible(driver, first_name_id), "Updated")
    clear_and_type(driver.find_element(By.ID, last_name_id), "AdminManaged")

    assert driver.find_element(By.ID, email_input_id).get_attribute("value") == email

    select_by_visible_text(driver.find_element(By.ID, role_id), "Operator")
    select_by_visible_text(driver.find_element(By.ID, category_select_id), category_name)

    set_checkbox(driver.find_element(By.ID, active_id), True)
    set_checkbox(driver.find_element(By.ID, notifications_id), False)

    click_when_ready(driver, save_id)

    wait_text_contains(driver, "admin-success", f"User #{user_id} updated.")

    updated_row = wait_row_with_text(driver, ADMIN_USER_ROW_PREFIX, email)

    assert dom_id_suffix(updated_row, ADMIN_USER_ROW_PREFIX) == user_id
    assert driver.find_element(By.ID, first_name_id).get_attribute("value") == "Updated"
    assert driver.find_element(By.ID, last_name_id).get_attribute("value") == "AdminManaged"
    assert driver.find_element(By.ID, email_input_id).get_attribute("value") == email
    assert driver.find_element(By.ID, active_id).is_selected() is True
    assert driver.find_element(By.ID, notifications_id).is_selected() is False


@pytest.mark.e2e
def test_uc14_admin_duplicate_category_shows_error(driver):
    """UC-14 extension: Duplicate category configuration is rejected and reported."""
    go_to_admin_page(driver)

    category_name = unique_label("Selenium Duplicate Category")
    create_category_through_admin_ui(driver, category_name)

    clear_and_type(wait_visible(driver, "admin-new-category-name"), category_name)
    click_when_ready(driver, "admin-new-category-submit")

    error = wait_visible(driver, "admin-error")
    assert error.text.strip(), "Expected duplicate category submission to show an admin error."


@pytest.mark.e2e
def test_uc14_admin_area_is_not_available_to_citizens(driver):
    """UC-14 access control: A citizen cannot open administrator configuration."""
    login(driver, CITIZEN_EMAIL, CITIZEN_PASSWORD)
    driver.get(BASE_URL + "/admin")

    wait_visible(driver, "public-map-title")

    assert not driver.find_elements(By.ID, "admin-page")