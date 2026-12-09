import os

from selenium import webdriver

from selenium.webdriver.common.by import By

from selenium.webdriver.common.keys import Keys

from selenium.webdriver.support.ui import WebDriverWait

from selenium.webdriver.support import expected_conditions as EC

from selenium.common.exceptions import (
    ElementClickInterceptedException,
    TimeoutException,
)

from selenium.webdriver.common.action_chains import ActionChains

os.environ["SE_OFFLINE"] = "true"

# Lead gen specialist account credentials

EMAIL = "umikoh16@gmail.com"
PASSWORD = "bimbimpogi123"

# Lead details (valid values used for every field that is NOT left blank)

LEAD_NAME = "John Doe"

LEAD_TYPE = "Cafe"

PHONE = "09123456789"

STREET = "123 Main St"

CITY = "Angeles City"

POSTCODE = "2009"

LEAD_EMAIL = "john@example.com"

# Form fields in the same order as the test case steps.
# (label, form field name, valid value)
FORM_FIELDS = [
    ("Name", "name", LEAD_NAME),
    ("Type", "type", LEAD_TYPE),
    ("Phone Number", "phonenumber", PHONE),
    ("Street Address", "streetaddress", STREET),
    ("City", "city", CITY),
    ("Postcode", "postcode", POSTCODE),
    ("Email Address", "emailaddress", LEAD_EMAIL),
]

# ==========================================
# STEP 1: OPEN CHROME
# ==========================================

options = webdriver.ChromeOptions()

# Open Chrome in a maximized window

options.add_argument("--start-maximized")

# Set browser zoom to 80%

options.add_argument("--force-device-scale-factor=0.8")

driver = webdriver.Chrome(options=options)

wait = WebDriverWait(driver, 60)

# Short wait used to check whether the success message appears.
short_wait = WebDriverWait(driver, 5)

# Fields that failed validation (lead was saved even though a field was blank).
failed_fields = []


def open_add_new_lead_page():
    # Go to the Leads page first so the Add New Lead form is reset.
    leads_link = wait.until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                "//li[contains(@class,'ps-menuitem-root')]"
                "[.//*[normalize-space()='Leads']]",
            )
        )
    )
    leads_link.click()

    add_lead_link = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//*[normalize-space()='Add New Lead']"))
    )
    add_lead_link.click()

    wait.until(EC.visibility_of_element_located((By.NAME, "name")))


def select_lead_type(lead_type):
    # Locate the Material UI dropdown.
    type_dropdown = wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, '[role="combobox"]'))
    )
    type_dropdown.click()

    # Locate the exact option using its data-value.
    option_locator = (By.CSS_SELECTOR, f'li[role="option"][data-value="{lead_type}"]')

    type_option = wait.until(EC.visibility_of_element_located(option_locator))

    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", type_option)

    try:
        wait.until(EC.element_to_be_clickable(option_locator)).click()

    except ElementClickInterceptedException:
        print("Option click was intercepted. Trying keyboard selection...")

        type_dropdown = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, '[role="combobox"]'))
        )
        type_dropdown.send_keys(lead_type)
        type_dropdown.send_keys(Keys.ENTER)


def fill_form(blank_name):
    for label, field_name, value in FORM_FIELDS:
        if field_name == blank_name:
            print(f"{label} left blank.")
            continue

        if field_name == "type":
            select_lead_type(value)
        else:
            field = wait.until(EC.visibility_of_element_located((By.NAME, field_name)))
            field.send_keys(value)

        print(f"{label} entered.")


def lead_was_submitted():
    # The system shows 'New lead added!' only when the lead is saved.
    try:
        short_wait.until(
            EC.visibility_of_element_located(
                (By.XPATH, "//*[normalize-space()='New lead added!']")
            )
        )
        ActionChains(driver).send_keys(Keys.ESCAPE).perform()
        return True

    except TimeoutException:
        return False


try:
    print("Test Case TC-SORTR-07")
    print("-----------------------------------")

    # ==========================================
    # STEP 2: OPEN THE WEBSITE
    # ==========================================

    driver.get("https://automaticleaddistribution.onrender.com/")

    print("Website opened.")

    # ==========================================
    # STEP 3: ENTER EMAIL
    # ==========================================

    email_field = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, 'input[type="email"]'))
    )

    email_field.send_keys(EMAIL)

    print("Email entered.")

    # ==========================================
    # STEP 4: ENTER PASSWORD
    # ==========================================

    password_field = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, 'input[type="password"]'))
    )

    password_field.send_keys(PASSWORD)

    print("Password entered.")

    # ==========================================
    # STEP 5: CLICK LOG IN
    # ==========================================

    login_button = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Log In']"))
    )

    login_button.click()

    print("Log In button clicked.")

    # ==========================================
    # STEP 6: WAIT FOR DASHBOARD
    # ==========================================

    wait.until(
        EC.visibility_of_element_located((By.XPATH, "//*[normalize-space()='DASHBOARD']"))
    )

    print("Login successful.")

    # ==========================================
    # STEP 7: OPEN ADD NEW LEAD
    # ==========================================

    add_lead_link = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//*[normalize-space()='Add New Lead']"))
    )

    add_lead_link.click()

    wait.until(EC.visibility_of_element_located((By.NAME, "name")))

    print("Add New Lead page opened.")
    print("[PASS] Add New Lead form is displayed.")

    # ==========================================
    # STEPS 8-14: LEAVE ONE REQUIRED FIELD BLANK AND SUBMIT
    # ==========================================

    for label, field_name, value in FORM_FIELDS:
        print("-----------------------------------")
        print(f"Scenario: {label} left blank")

        # Reopen the form so each scenario starts with empty fields.
        if field_name != "name":
            open_add_new_lead_page()

        fill_form(field_name)

        submit_button = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[type="submit"]'))
        )

        submit_button.click()

        print("Submit button clicked.")

        if lead_was_submitted():
            print(f"[FAIL] {label} is blank but the lead was submitted.")
            failed_fields.append(label)
        else:
            print(f"[PASS] {label} is required. The lead was not submitted.")

    # ==========================================
    # STEP 15: OPEN THE LEADS PAGE
    # ==========================================

    print("-----------------------------------")
    print("Opening Leads page...")

    leads_link = wait.until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                "//li[contains(@class,'ps-menuitem-root')]"
                "[.//*[normalize-space()='Leads']]",
            )
        )
    )

    leads_link.click()

    print("Leads page opened.")

    # ==========================================
    # STEP 16: VERIFY NO INCOMPLETE LEAD WAS SAVED
    # ==========================================

    print("Searching for the incomplete leads...")

    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//li[contains(@class,'ps-menuitem-root')]")
        )
    )

    saved_leads = driver.find_elements(
        By.XPATH, f"//*[normalize-space()='{LEAD_NAME}']"
    )

    print("-----------------------------------")

    if saved_leads:
        print(f"[FAIL] {len(saved_leads)} lead(s) named {LEAD_NAME} found in the Leads list.")
        failed_fields.append("Leads list")
    else:
        print("[PASS] No new lead was saved.")

    # ==========================================
    # FINAL RESULT
    # ==========================================

    print("-----------------------------------")

    if failed_fields:
        print("TEST TC-SORTR-07 FAILED")
        print("Validation missing or incorrect for: " + ", ".join(failed_fields))
    else:
        print("TEST TC-SORTR-07 PASSED - All required fields are validated!")

    print("-----------------------------------")

except TimeoutException:
    print("-----------------------------------")
    print("TEST FAILED")
    print("A required element did not appear in time.")
    print("Check the last progress message above.")
    print("Current URL:", driver.current_url)
    print("-----------------------------------")

except Exception as error:
    print("-----------------------------------")
    print("TEST FAILED")
    print("An unexpected error occurred:")
    print(error)
    print("-----------------------------------")

finally:
    input("\nPress Enter to close the browser...")

    driver.quit()