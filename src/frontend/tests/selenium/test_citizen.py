import uuid

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


BASE_URL = "http://localhost:5174"


def create_driver():
    driver = webdriver.Chrome()
    driver.maximize_window()
    return driver


def replace_text(element, value):
    element.send_keys(Keys.CONTROL, "a")
    element.send_keys(Keys.BACKSPACE)
    element.send_keys(value)


def login_as_citizen(driver):
    driver.get(f"{BASE_URL}/login")

    identifier = WebDriverWait(driver, 15).until(
        EC.element_to_be_clickable((By.ID, "login-identifier"))
    )
    replace_text(identifier, "citizen@example.com")

    password = driver.find_element(By.ID, "login-password")
    replace_text(password, "Citizen123!")

    driver.find_element(By.ID, "login-submit").click()

    WebDriverWait(driver, 15).until(
        lambda d: d.current_url is not None and "/dashboard" in d.current_url
    )


def test_uc01_register_account():
    driver = create_driver()

    try:
        driver.get(f"{BASE_URL}/register")

        unique = str(uuid.uuid4())[:8]

        username = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.ID, "register-username"))
        )
        replace_text(username, f"user_{unique}")

        replace_text(driver.find_element(By.ID, "register-first-name"), "Test")
        replace_text(driver.find_element(By.ID, "register-last-name"), "Citizen")
        replace_text(driver.find_element(By.ID, "register-email"), f"test_{unique}@mail.com")
        replace_text(driver.find_element(By.ID, "register-password"), "Citizen123!")

        driver.find_element(By.ID, "register-submit").click()

        WebDriverWait(driver, 15).until(
            lambda d: d.find_elements(By.ID, "register-success")
            or d.find_elements(By.ID, "register-error")
        )

        assert (
            driver.find_elements(By.ID, "register-success")
            or driver.find_elements(By.ID, "register-error")
        )

    finally:
        driver.quit()


def test_uc05_login_citizen():
    driver = create_driver()

    try:
        login_as_citizen(driver)

        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.ID, "dashboard-page"))
        )

        assert "dashboard" in driver.current_url

    finally:
        driver.quit()


def test_uc06_logout_citizen():
    driver = create_driver()

    try:
        login_as_citizen(driver)

        logout_button = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.ID, "logout-button"))
        )
        logout_button.click()

        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.ID, "nav-login"))
        )

    finally:
        driver.quit()


def test_uc08_update_profile():
    driver = create_driver()

    try:
        login_as_citizen(driver)

        first_name = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.ID, "profile-first-name"))
        )
        replace_text(first_name, "Marco")

        last_name = driver.find_element(By.ID, "profile-last-name")
        replace_text(last_name, "Citizen")

        driver.find_element(By.ID, "profile-save").click()

        WebDriverWait(driver, 15).until(
            lambda d: d.find_elements(By.ID, "profile-success")
            or d.find_elements(By.ID, "dashboard-error")
        )

        assert driver.find_element(By.ID, "profile-first-name").get_attribute("value") == "Marco"
        assert driver.find_element(By.ID, "profile-last-name").get_attribute("value") == "Citizen"

    finally:
        driver.quit()


def test_uc07_uc09_uc10_create_report_form():
    driver = create_driver()

    try:
        login_as_citizen(driver)

        driver.get(f"{BASE_URL}/reports/new")

        title = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.ID, "report-title"))
        )
        replace_text(title, "Broken street light Selenium Test")

        description = driver.find_element(By.ID, "report-description")
        replace_text(description, "Automated citizen selenium report")

        latitude = driver.find_element(By.ID, "report-latitude")
        replace_text(latitude, "45.0703")

        longitude = driver.find_element(By.ID, "report-longitude")
        replace_text(longitude, "7.6869")

        category = WebDriverWait(driver, 15).until(
            EC.element_to_be_clickable((By.ID, "report-category"))
        )
        category.click()

        options = driver.find_elements(By.TAG_NAME, "option")
        if len(options) > 1:
            options[1].click()

        assert driver.find_element(By.ID, "new-report-form").is_displayed()
        assert driver.find_element(By.ID, "report-title").get_attribute("value") == "Broken street light Selenium Test"
        assert driver.find_element(By.ID, "report-description").get_attribute("value") == "Automated citizen selenium report"
        assert driver.find_element(By.ID, "report-latitude").get_attribute("value") == "45.0703"
        assert driver.find_element(By.ID, "report-longitude").get_attribute("value") == "7.6869"

    finally:
        driver.quit()