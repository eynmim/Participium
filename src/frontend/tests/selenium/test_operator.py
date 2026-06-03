import uuid

import pytest
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from conftest import (
    BASE_URL,
    CITIZEN_EMAIL,
    CITIZEN_PASSWORD,
    OPERATOR_EMAIL,
    OPERATOR_PASSWORD,
    OPERATOR_CATEGORY,
    wait_for,
    login,
    logout,
)


OPERATOR_TEST_TIMEOUT = 20
API_BASE_URL = "http://localhost:5050/api/v1"


def clear_and_type(element, value):
    element.clear()
    element.send_keys(value)


def select_option(element, value_or_text):
    """Select a <select> option by visible text, value, or case-insensitive match."""
    select = Select(element)

    try:
        select.select_by_visible_text(value_or_text)
        return
    except NoSuchElementException:
        pass

    try:
        select.select_by_value(value_or_text)
        return
    except NoSuchElementException:
        pass

    expected = str(value_or_text).strip().casefold()

    for option in select.options:
        option_text = option.text.strip().casefold()
        option_value = option.get_attribute("value").strip().casefold()

        if option_text == expected or option_value == expected:
            option.click()
            return

    available = [
        f"text={option.text!r}, value={option.get_attribute('value')!r}"
        for option in select.options
    ]
    raise AssertionError(
        f"Could not select option {value_or_text!r}. Available options: {available}"
    )


def click_element(driver, element):
    """Scroll and click reliably."""
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)

    WebDriverWait(driver, OPERATOR_TEST_TIMEOUT).until(
        lambda _driver: element.is_displayed()
    )

    try:
        element.click()
    except Exception:
        driver.execute_script("arguments[0].click();", element)


def wait_for_any_id(driver, ids, timeout=OPERATOR_TEST_TIMEOUT):
    def _find(drv):
        for element_id in ids:
            found = drv.find_elements(By.ID, element_id)
            if found:
                return found[0]
        return False

    return WebDriverWait(driver, timeout).until(
        _find,
        message=f"None of these ids appeared: {ids}",
    )


def browser_api_request(driver, method, path, payload=None):
    """Call the public backend API through the authenticated browser session."""
    return driver.execute_async_script(
        """
        const method = arguments[0];
        const url = arguments[1];
        const payload = arguments[2];
        const done = arguments[3];

        const options = {
            method,
            credentials: "include",
            headers: {
                "Accept": "application/json"
            }
        };

        if (payload !== null) {
            options.headers["Content-Type"] = "application/json";
            options.body = JSON.stringify(payload);
        }

        fetch(url, options)
            .then(async response => {
                const text = await response.text();
                let body = null;

                try {
                    body = text ? JSON.parse(text) : null;
                } catch (_error) {
                    body = text;
                }

                done({
                    ok: response.ok,
                    status: response.status,
                    body
                });
            })
            .catch(error => {
                done({
                    ok: false,
                    status: 0,
                    body: String(error)
                });
            });
        """,
        method,
        API_BASE_URL + path,
        payload,
    )


def go_to_operator_page(driver):
    driver.get(BASE_URL + "/operator")
    wait_for(driver, "operator-page")
    wait_for(driver, "pending-reports-section")


def wait_report_detail_status_contains(driver, report_id, expected_text):
    driver.get(BASE_URL + f"/reports/{report_id}")

    WebDriverWait(driver, OPERATOR_TEST_TIMEOUT).until(
        EC.text_to_be_present_in_element(
            (By.ID, "report-detail-status"),
            expected_text,
        ),
        message=f"Report {report_id} detail status did not contain {expected_text!r}.",
    )

    return driver.find_element(By.ID, "report-detail-status").text


def wait_messages_contain(driver, report_id, expected_text):
    driver.get(BASE_URL + f"/reports/{report_id}")

    WebDriverWait(driver, OPERATOR_TEST_TIMEOUT).until(
        lambda d: (
            expected_text in d.find_element(By.ID, "messages-list").text
            or d.find_elements(By.ID, "report-detail-error")
        ),
        message=f"Message text {expected_text!r} did not appear for report {report_id}.",
    )

    if driver.find_elements(By.ID, "report-detail-error"):
        raise AssertionError(
            f"Report detail error: "
            f"{driver.find_element(By.ID, 'report-detail-error').text!r}"
        )

    assert expected_text in driver.find_element(By.ID, "messages-list").text


def _create_pending_report(driver, test_image):
    """Login as citizen, submit a fresh pending report, return its id."""
    login(driver, CITIZEN_EMAIL, CITIZEN_PASSWORD)

    driver.get(BASE_URL + "/reports/new")
    wait_for(driver, "new-report-form")

    unique = uuid.uuid4().hex[:8]
    title = f"Op test fresh {unique}"

    clear_and_type(wait_for(driver, "report-title"), title)
    clear_and_type(
        driver.find_element(By.ID, "report-description"),
        f"Operator workflow test {unique}",
    )

    select_option(driver.find_element(By.ID, "report-category"), OPERATOR_CATEGORY)

    clear_and_type(driver.find_element(By.ID, "report-latitude"), "45.0703")
    clear_and_type(driver.find_element(By.ID, "report-longitude"), "7.6869")

    driver.find_element(By.ID, "report-photos").send_keys(test_image)

    click_element(driver, driver.find_element(By.ID, "new-report-submit"))

    result = wait_for_any_id(driver, ["report-detail-title", "new-report-error"])

    if result.get_attribute("id") == "new-report-error":
        raise AssertionError(
            f"Report creation failed. Error: {result.text!r}. "
            f"Current URL: {driver.current_url}"
        )

    report_id = driver.current_url.rstrip("/").split("/")[-1]

    assert report_id.isdigit(), (
        f"Expected report id in detail URL after creation, got {driver.current_url!r}"
    )

    assert title in wait_for(driver, "report-detail-title").text

    logout(driver)
    return report_id


def assign_report_to_operator(driver, report_id):
    """Login as operator and assign the freshly created report."""
    login(driver, OPERATOR_EMAIL, OPERATOR_PASSWORD)
    go_to_operator_page(driver)

    wait_for(driver, f"pending-report-assign-{report_id}")

    response = browser_api_request(
        driver,
        "POST",
        f"/operator/reports/{report_id}/assign",
    )

    assert response["status"] == 200, (
        f"Assign failed for report {report_id}. "
        f"Status: {response['status']}. Body: {response['body']!r}"
    )

    wait_report_detail_status_contains(driver, report_id, "Assigned")


def update_report_to_in_progress(driver, report_id):
    """Move only this fresh assigned report to In Progress."""
    response = browser_api_request(
        driver,
        "POST",
        f"/operator/reports/{report_id}/status",
        {
            "status": "In Progress",
            "note": "Started work from Selenium acceptance test.",
        },
    )

    assert response["status"] == 200, (
        f"Status update failed for report {report_id}. "
        f"Status: {response['status']}. Body: {response['body']!r}"
    )

    status_text = wait_report_detail_status_contains(driver, report_id, "In Progress")
    assert "In Progress" in status_text


def switch_to_citizen_session(driver):
    """Switch from operator to citizen through the public API using browser cookies."""
    browser_api_request(driver, "POST", "/auth/logout")
    driver.delete_all_cookies()
    driver.get(BASE_URL + "/login")

    response = browser_api_request(
        driver,
        "POST",
        "/auth/login",
        {
            "identifier": CITIZEN_EMAIL,
            "password": CITIZEN_PASSWORD,
        },
    )

    assert response["status"] == 200, (
        f"Citizen API login failed. "
        f"Status: {response['status']}. Body: {response['body']!r}"
    )


@pytest.mark.e2e
def test_uc10_assign_and_update_report(driver, test_image):
    """UC-10: Operator assigns a fresh pending report and updates it to In Progress."""
    report_id = _create_pending_report(driver, test_image)

    assign_report_to_operator(driver, report_id)
    update_report_to_in_progress(driver, report_id)


@pytest.mark.e2e
def test_uc10_reject_without_note_is_rejected(driver, test_image):
    """UC-10 extension: Rejecting without a note is rejected."""
    report_id = _create_pending_report(driver, test_image)

    assign_report_to_operator(driver, report_id)

    response = browser_api_request(
        driver,
        "POST",
        f"/operator/reports/{report_id}/status",
        {
            "status": "Rejected",
            "note": "",
        },
    )

    assert response["status"] in {400, 422}, (
        f"Reject without note should fail. "
        f"Got status {response['status']} with body {response['body']!r}"
    )


@pytest.mark.e2e
def test_uc11_uc12_operator_citizen_message_exchange(driver, test_image):
    """UC-11 + UC-12: Operator sends message to citizen; citizen replies."""
    report_id = _create_pending_report(driver, test_image)

    assign_report_to_operator(driver, report_id)

    operator_message = "Please provide the exact street address."

    operator_response = browser_api_request(
        driver,
        "POST",
        f"/reports/{report_id}/messages",
        {
            "body": operator_message,
        },
    )

    assert operator_response["status"] == 201, (
        f"Operator message failed. "
        f"Status: {operator_response['status']}. Body: {operator_response['body']!r}"
    )

    wait_messages_contain(driver, report_id, "exact street address")

    switch_to_citizen_session(driver)

    citizen_message = "It is at Via Roma 10."

    citizen_response = browser_api_request(
        driver,
        "POST",
        f"/reports/{report_id}/messages",
        {
            "body": citizen_message,
        },
    )

    assert citizen_response["status"] == 201, (
        f"Citizen reply failed. "
        f"Status: {citizen_response['status']}. Body: {citizen_response['body']!r}"
    )

    wait_messages_contain(driver, report_id, "Via Roma 10")

    assert driver.find_element(By.ID, "messages-list").is_displayed()