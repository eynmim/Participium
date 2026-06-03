import uuid
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from conftest import BASE_URL, CITIZEN_EMAIL, CITIZEN_PASSWORD, OPERATOR_CATEGORY, TIMEOUT, wait_for, login


@pytest.mark.e2e
def test_uc03_submit_report(driver, test_image):
    """UC-03: Submit report - citizen creates a geo-located report with photo."""
    login(driver, CITIZEN_EMAIL, CITIZEN_PASSWORD)

    driver.get(BASE_URL + "/reports/new")
    title = f"Test report {uuid.uuid4().hex[:6]}"

    wait_for(driver, "report-title").send_keys(title)
    driver.find_element(By.ID, "report-description").send_keys("Automated test description")
    Select(driver.find_element(By.ID, "report-category")).select_by_visible_text(OPERATOR_CATEGORY)
    driver.find_element(By.ID, "report-photos").send_keys(test_image)
    driver.find_element(By.ID, "new-report-submit").click()

    assert "Pending Approval" in wait_for(driver, "report-detail-status").text


@pytest.mark.e2e
def test_uc03_submit_anonymous_report(driver, test_image):
    """UC-03 + FR-05: Submit report marked anonymous - report is created successfully."""
    login(driver, CITIZEN_EMAIL, CITIZEN_PASSWORD)

    driver.get(BASE_URL + "/reports/new")

    wait_for(driver, "report-title").send_keys(f"Anon report {uuid.uuid4().hex[:6]}")
    driver.find_element(By.ID, "report-description").send_keys("Anonymous test")
    driver.find_element(By.ID, "report-anonymous").click()
    driver.find_element(By.ID, "report-photos").send_keys(test_image)
    driver.find_element(By.ID, "new-report-submit").click()

    assert wait_for(driver, "report-detail-title").is_displayed()
    assert "Pending Approval" in wait_for(driver, "report-detail-status").text


@pytest.mark.e2e
def test_uc07_follow_report(driver):
    """UC-07: Follow report - citizen follows a public report and the button toggles."""
    login(driver, CITIZEN_EMAIL, CITIZEN_PASSWORD)

    driver.get(BASE_URL)

    wait_for(driver, "public-report-table-body")

    WebDriverWait(driver, 15).until(
    lambda d: len(
        d.find_elements(By.CSS_SELECTOR, "#public-report-table-body a")
    ) > 0
    )

    driver.find_element(
        By.CSS_SELECTOR,
        "#public-report-table-body a"
    ).click()
    
    #wait_for(driver, "public-report-table-body")
    #driver.find_element(By.CSS_SELECTOR, "#public-report-table-body a").click()

    follow_btn = wait_for(driver, "follow-button")
    initial_text = follow_btn.text
    follow_btn.click()
    

    expected = "Unfollow report" if "Follow report" == initial_text else "Follow report"
    WebDriverWait(driver, TIMEOUT).until(
        EC.text_to_be_present_in_element((By.ID, "follow-button"), expected)
    )
    assert driver.find_element(By.ID, "follow-button").text == expected


@pytest.mark.e2e
def test_uc15_manage_profile(driver):
    """UC-15: Manage citizen profile - toggle email notification preference and save."""
    login(driver, CITIZEN_EMAIL, CITIZEN_PASSWORD)

    driver.get(BASE_URL + "/dashboard")
    wait_for(driver, "profile-email-notifications").click()
    driver.find_element(By.ID, "profile-save").click()

    assert wait_for(driver, "profile-success").is_displayed()