
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import (
    TimeoutException,
    ElementClickInterceptedException
)
from selenium.webdriver.common.action_chains import ActionChains

# ==========================================
# TEST CASE: TC-SORTR-06
# ADD NEW LEAD
# ==========================================

EMAIL = "umikoh16@gmail.com"
PASSWORD = "bimbimpogi123"

# LEAD INFORMATION
LEAD_NAME = "Gusto ko ang matanda 4"
LEAD_TYPE = "Cafe"
PHONE = "0472839578"
STREET = "123 Main St"
CITY = "Angeles City"
POSTCODE = "2009"
LEAD_EMAIL = "john@example.com"


# ==========================================
# STEP 1: OPEN CHROME
# ==========================================
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
options.add_argument("--force-device-scale-factor=0.8")

driver = webdriver.Chrome(options=options)
driver.maximize_window()

wait = WebDriverWait(driver, 30)
longwait = WebDriverWait(driver, 60)


# ==========================================
# FUNCTION: SELECT LEAD TYPE
# ==========================================

def select_lead_type():

    print("Selecting Lead Type:", LEAD_TYPE)

    # First, check if it is a regular HTML dropdown
    dropdowns = driver.find_elements(
        By.CSS_SELECTOR, "select"
    )

    for dropdown in dropdowns:

        if dropdown.is_displayed():

            try:
                Select(dropdown).select_by_visible_text(
                    LEAD_TYPE
                )

                print("[PASS] Lead type selected:", LEAD_TYPE)
                return

            except Exception:
                continue

    # Find custom dropdown (Material UI)
    type_dropdown = wait.until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, '[role="combobox"]')
        )
    )

    type_dropdown.click()

    print("Dropdown opened.")

    # Search using visible option text
    option_xpath = (
        "//*[@role='option' and "
        f"normalize-space(.)='{LEAD_TYPE}']"
        " | //li[normalize-space(.)='"
        + LEAD_TYPE +
        "']"
    )

    try:

        type_option = wait.until(
            EC.visibility_of_element_located(
                (By.XPATH, option_xpath)
            )
        )

        driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            type_option
        )

        try:
            type_option.click()

        except ElementClickInterceptedException:
            driver.execute_script(
                "arguments[0].click();",
                type_option
            )

    except TimeoutException:

        print("Option not found. Trying keyboard selection.")

        type_dropdown = wait.until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, '[role="combobox"]')
            )
        )

        type_dropdown.send_keys(LEAD_TYPE)
        type_dropdown.send_keys(Keys.ENTER)

    # Verify selection
    wait.until(
        lambda d: any(
            LEAD_TYPE == element.get_attribute("value")
            or LEAD_TYPE == element.text.strip()
            for element in d.find_elements(
                By.CSS_SELECTOR, '[role="combobox"]'
            )
        )
        or any(
            option.get_attribute("aria-selected") == "true"
            and option.text.strip() == LEAD_TYPE
            for option in d.find_elements(
                By.CSS_SELECTOR, '[role="option"]'
            )
        )
    )

    print("[PASS] Lead type selected:", LEAD_TYPE)


# ==========================================
# MAIN TEST
# ==========================================

try:

    print("===================================")
    print("TEST CASE: TC-SORTR-06")
    print("ADD NEW LEAD")
    print("===================================")

    # STEP 2: OPEN WEBSITE

    driver.get(
        "https://automaticleaddistribution.onrender.com"
    )

    print("Website opened.")

    # STEP 3: ENTER LOGIN EMAIL

    email_field = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, 'input[type="email"]')
        )
    )

    email_field.send_keys(EMAIL)

    # STEP 4: ENTER PASSWORD

    password_field = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, 'input[type="password"]')
        )
    )

    password_field.send_keys(PASSWORD)

    # STEP 5: CLICK LOGIN

    login_button = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//button[normalize-space()='Log In']")
        )
    )

    login_button.click()

    print("Login submitted.")

    # STEP 6: VERIFY DASHBOARD

    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[normalize-space()='DASHBOARD']")
        )
    )

    print("[PASS] Login successful.")

    # STEP 7: OPEN ADD NEW LEAD

    add_lead_link = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, "//*[normalize-space()='Add New Lead']")
        )
    )

    add_lead_link.click()

    print("Add New Lead page opened.")

    # STEP 8: ENTER NAME

    name_field = wait.until(
        EC.visibility_of_element_located(
            (By.NAME, "name")
        )
    )

    name_field.send_keys(LEAD_NAME)

    print("Name entered.")

    # STEP 9: SELECT LEAD TYPE

    select_lead_type()

    # STEP 10: ENTER PHILIPPINE PHONE NUMBER

    phone_field = wait.until(
        EC.visibility_of_element_located(
            (By.NAME, "phonenumber")
        )
    )

    phone_field.send_keys(PHONE)

    print("Philippine phone number entered:", PHONE)

    # STEP 11: ENTER STREET ADDRESS

    street_field = wait.until(
        EC.visibility_of_element_located(
            (By.NAME, "streetaddress")
        )
    )

    street_field.send_keys(STREET)

    print("Street address entered.")

    # STEP 12: ENTER CITY

    city_field = wait.until(
        EC.visibility_of_element_located(
            (By.NAME, "city")
        )
    )

    city_field.send_keys(CITY)

    print("City entered.")

    # STEP 13: ENTER POSTCODE

    postcode_field = wait.until(
        EC.visibility_of_element_located(
            (By.NAME, "postcode")
        )
    )

    postcode_field.send_keys(POSTCODE)

    print("Postcode entered.")

    # STEP 14: ENTER EMAIL ADDRESS

    lead_email_field = wait.until(
        EC.visibility_of_element_located(
            (By.NAME, "emailaddress")
        )
    )

    lead_email_field.send_keys(LEAD_EMAIL)

    print("Lead email entered.")

    print("===================================")
    print("ALL LEAD INFORMATION ENTERED")
    print("===================================")

    # STEP 15: CLICK SUBMIT

    submit_button = wait.until(
        EC.element_to_be_clickable(
            (By.CSS_SELECTOR, 'button[type="submit"]')
        )
    )

    submit_button.click()

    print("Submit button clicked.")

    # STEP 16: VERIFY SUCCESS MESSAGE

    longwait.until(
        EC.visibility_of_element_located(
            (
                By.XPATH,
                "//*[normalize-space()='New lead added!']"
            )
        )
    )

    print("[PASS] Lead successfully added.")

    print("Success popup closed.")
    ActionChains(driver).send_keys(Keys.ESCAPE).perform()

    # STEP 18: OPEN LEADS LIST

    leads_link = wait.until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                "//li[contains(@class,'ps-menuitem-root')]"
                "[.//*[normalize-space()='Leads']]"
            )
        )
    )

    leads_link.click()

    print("Leads page opened.")

    # STEP 19: VERIFY NEW LEAD

    created_lead = wait.until(
        EC.visibility_of_element_located(
            (
                By.XPATH,
                f"//*[normalize-space()='{LEAD_NAME}']"
            )
        )
    )

    if created_lead.is_displayed():

        print("===================================")
        print("[PASS] TEST CASE TC-SORTR-06")
        print("New lead appears in Leads list.")
        print("Name:", LEAD_NAME)
        print("Type:", LEAD_TYPE)
        print("Phone:", PHONE)
        print("Street:", STREET)
        print("City:", CITY)
        print("Postcode:", POSTCODE)
        print("Email:", LEAD_EMAIL)
        print("===================================")


except TimeoutException:

    print("===================================")
    print("[FAIL] TC-SORTR-06")
    print("Element not found or timed out.")
    print("Current URL:", driver.current_url)

    driver.save_screenshot("TC_SORTR_06_error.png")

    print("Screenshot saved.")
    print("===================================")


except Exception as error:

    print("===================================")
    print("[FAIL] TC-SORTR-06")
    print("Error:", error)

    driver.save_screenshot("TC_SORTR_06_error.png")

    print("Screenshot saved.")
    print("===================================")


finally:

    input("Press ENTER to close browser...")
    driver.quit()
