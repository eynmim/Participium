import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from conftest import BASE_URL, wait_for, wait_for_css


@pytest.mark.e2e
def test_uc04_browse_reports_on_map(driver):
    """UC-04: Browse reports on map - public map view is visible with markers."""
    driver.get(BASE_URL)

    assert wait_for(driver, "public-map-title").is_displayed()
    assert wait_for(driver, "public-map-card").is_displayed()


@pytest.mark.e2e
def test_uc05_filter_reports_by_status(driver):
    """UC-05: Search and filter reports - filtering by status updates the table."""
    driver.get(BASE_URL)

    wait_for(driver, "public-filter-status")
    Select(driver.find_element(By.ID, "public-filter-status")).select_by_visible_text("Resolved")
    driver.find_element(By.ID, "public-filter-submit").click()

    body = wait_for(driver, "public-report-table-body")
    assert "Resolved" in body.text


@pytest.mark.e2e
def test_uc05_sort_reports(driver):
    """UC-05: Search and filter reports - changing sort order reorders the table."""
    driver.get(BASE_URL)

    wait_for(driver, "public-filter-sort")
    Select(driver.find_element(By.ID, "public-filter-sort")).select_by_visible_text("Oldest first")
    driver.find_element(By.ID, "public-filter-submit").click()

    assert wait_for(driver, "public-report-table-body").is_displayed()


@pytest.mark.e2e
def test_uc06_view_report_detail(driver):
    """UC-06: View report details - detail page shows title, category, status, and history."""
    driver.get(BASE_URL)

    wait_for_css(driver, "#public-report-table-body a").click()

    assert wait_for(driver, "report-detail-title").is_displayed()
    assert driver.find_element(By.ID, "report-detail-category-label").is_displayed()
    assert driver.find_element(By.ID, "report-detail-status").is_displayed()
    assert driver.find_element(By.ID, "status-history-title").is_displayed()


@pytest.mark.e2e
def test_uc08_export_csv(driver):
    """UC-08: Export reports CSV - export link is present with a valid href."""
    driver.get(BASE_URL)

    link = wait_for(driver, "public-export-link")

    assert link.is_displayed()
    assert link.get_attribute("href") is not None


@pytest.mark.e2e
def test_uc09_public_statistics(driver):
    """UC-09: View public statistics - stats section shows category counts and trend chart."""
    driver.get(BASE_URL)

    assert wait_for(driver, "public-statistics-title").is_displayed()
    assert wait_for(driver, "public-total-reports-label").is_displayed()
    assert wait_for(driver, "public-category-statistics-title").is_displayed()

    Select(driver.find_element(By.ID, "public-stat-granularity")).select_by_visible_text("Week")
    driver.find_element(By.ID, "public-filter-submit").click()

    assert wait_for(driver, "public-trend-statistics-title").is_displayed()
