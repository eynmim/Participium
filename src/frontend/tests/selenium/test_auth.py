import uuid
import pytest
from selenium.webdriver.common.by import By

from conftest import BASE_URL, CITIZEN_EMAIL, CITIZEN_PASSWORD, wait_for, login


@pytest.mark.e2e
def test_uc02_login(driver):
    """UC-02: Login - authenticate with valid credentials and land on dashboard."""
    driver.get(BASE_URL + "/login")
    wait_for(driver, "login-identifier").clear()
    driver.find_element(By.ID, "login-identifier").send_keys(CITIZEN_EMAIL)
    driver.find_element(By.ID, "login-password").clear()
    driver.find_element(By.ID, "login-password").send_keys(CITIZEN_PASSWORD)
    driver.find_element(By.ID, "login-submit").click()

    assert wait_for(driver, "logout-button").is_displayed()

@pytest.mark.e2e
def test_uc02_login_with_username(driver):
    """UC-02: Login using username instead of email."""

    driver.get(BASE_URL + "/login")

    wait_for(driver, "login-identifier").clear()
    driver.find_element(By.ID, "login-identifier").send_keys("citizen")

    driver.find_element(By.ID, "login-password").clear()
    driver.find_element(By.ID, "login-password").send_keys(CITIZEN_PASSWORD)

    driver.find_element(By.ID, "login-submit").click()

    assert wait_for(driver, "logout-button").is_displayed()

@pytest.mark.e2e
def test_uc02_login_invalid_credentials(driver):
    """UC-02 ext 4a: Invalid credentials do not create an authenticated session."""
    driver.get(BASE_URL + "/login")
    wait_for(driver, "login-identifier").clear()
    driver.find_element(By.ID, "login-identifier").send_keys("nobody@example.com")
    driver.find_element(By.ID, "login-password").clear()
    driver.find_element(By.ID, "login-password").send_keys("WrongPass1!")
    driver.find_element(By.ID, "login-submit").click()

    assert wait_for(driver, "login-error").is_displayed()


@pytest.mark.e2e
def test_uc16_logout(driver):
    """UC-16: Logout - terminate authenticated session and redirect to public area."""
    login(driver, CITIZEN_EMAIL, CITIZEN_PASSWORD)
    driver.find_element(By.ID, "logout-button").click()

    assert wait_for(driver, "nav-login").is_displayed()


@pytest.mark.e2e
def test_uc01_register(driver):
    """UC-01: Register account - create account, verify email, then log in successfully."""
    unique = uuid.uuid4().hex[:8]
    email = f"test_{unique}@example.com"
    password = "TestPass123!"

    driver.get(BASE_URL + "/register")
    wait_for(driver, "register-username").send_keys(f"user_{unique}")
    driver.find_element(By.ID, "register-first-name").send_keys("Test")
    driver.find_element(By.ID, "register-last-name").send_keys("User")
    driver.find_element(By.ID, "register-email").send_keys(email)
    driver.find_element(By.ID, "register-password").send_keys(password)
    driver.find_element(By.ID, "register-submit").click()

    assert wait_for(driver, "register-success").is_displayed()

    link = wait_for(driver, "verification-link")
    driver.get(link.get_attribute("href"))

    driver.get(BASE_URL + "/login")
    wait_for(driver, "login-identifier").clear()
    driver.find_element(By.ID, "login-identifier").send_keys(email)
    driver.find_element(By.ID, "login-password").clear()
    driver.find_element(By.ID, "login-password").send_keys(password)
    driver.find_element(By.ID, "login-submit").click()

    assert wait_for(driver, "logout-button").is_displayed()
    
@pytest.mark.e2e
def test_uc01_register_duplicate_email(driver):
    """UC-01 ext: Registration fails when email already exists."""

    driver.get(BASE_URL + "/register")

    unique = uuid.uuid4().hex[:8]

    wait_for(driver, "register-username").send_keys(f"user_{unique}")
    driver.find_element(By.ID, "register-first-name").send_keys("Test")
    driver.find_element(By.ID, "register-last-name").send_keys("User")

    driver.find_element(By.ID, "register-email").send_keys(CITIZEN_EMAIL)

    driver.find_element(By.ID, "register-password").send_keys("TestPass123!")

    driver.find_element(By.ID, "register-submit").click()

    assert wait_for(driver, "register-error").is_displayed()
