import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait, Select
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

def wait_visible(driver, element_id, timeout=TIMEOUT):
    return WebDriverWait(driver, timeout).until(
        EC.visibility_of_element_located((By.ID, element_id)),
        message=f"Element with id '{element_id}' was not visible.",
    )


def wait_clickable(driver, element_id, timeout=TIMEOUT):
    return WebDriverWait(driver, timeout).until(
        EC.element_to_be_clickable((By.ID, element_id)),
        message=f"Element with id '{element_id}' was not clickable.",
    )


def wait_row_with_text(driver, row_id_prefix, unique_text, timeout=TIMEOUT):
    selector = f"[id^='{row_id_prefix}']"

    def _find_row(drv):
        for row in drv.find_elements(By.CSS_SELECTOR, selector):
            if unique_text in row.text:
                return row
        return False

    return WebDriverWait(driver, timeout).until(
        _find_row,
        message=f"No row with id prefix '{row_id_prefix}' contained '{unique_text}'.",
    )


def clear_and_type(element, value):
    element.clear()
    element.send_keys(value)


def set_checkbox(element, checked):
    if element.is_selected() != checked:
        element.click()
    assert element.is_selected() == checked


def select_by_visible_text(element, text):
    Select(element).select_by_visible_text(text)


def click_when_ready(driver, element_id):
    element = wait_clickable(driver, element_id)
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
    element.click()
    return element


def dom_id_suffix(element, prefix):
    element_id = element.get_attribute("id")
    assert element_id.startswith(prefix), (
        f"Expected id prefix '{prefix}', got '{element_id}'."
    )
    return element_id[len(prefix):]


def login_as_admin(driver):
    login(driver, ADMIN_EMAIL, ADMIN_PASSWORD)
    wait_visible(driver, "admin-page")


def login_as_citizen(driver):
    login(driver, CITIZEN_EMAIL, CITIZEN_PASSWORD)