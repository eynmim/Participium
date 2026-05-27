import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By

BASE_URL = "http://localhost:5173"
TIMEOUT = 10

CITIZEN_EMAIL = "citizen@example.com"
CITIZEN_PASSWORD = "Citizen123!"
OPERATOR_EMAIL = "operator@example.com"
OPERATOR_PASSWORD = "Operator123!"
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "Admin123!"
OPERATOR_CATEGORY = "Roads and Urban Furniture"


@pytest.fixture
def driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1280,900")
    drv = webdriver.Chrome(options=options)
    yield drv
    drv.quit()


@pytest.fixture(scope="session")
def test_image(tmp_path_factory):
    p = tmp_path_factory.mktemp("imgs") / "photo.svg"
    p.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10">'
        '<rect width="10" height="10" fill="red"/></svg>'
    )
    return str(p)


def wait_for(driver, element_id, timeout=TIMEOUT):
    return WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((By.ID, element_id))
    )


def wait_for_css(driver, css_selector, timeout=TIMEOUT):
    return WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, css_selector))
    )


def login(driver, email, password):
    driver.get(BASE_URL + "/login")
    id_field = wait_for(driver, "login-identifier")
    id_field.clear()
    id_field.send_keys(email)
    pwd_field = driver.find_element(By.ID, "login-password")
    pwd_field.clear()
    pwd_field.send_keys(password)
    driver.find_element(By.ID, "login-submit").click()
    wait_for(driver, "logout-button")


def logout(driver):
    driver.find_element(By.ID, "logout-button").click()
    wait_for(driver, "nav-login")
