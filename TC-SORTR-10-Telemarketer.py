import os

from selenium import webdriver

from selenium.webdriver.common.by import By

from selenium.webdriver.common.keys import Keys

from selenium.webdriver.support.ui import WebDriverWait

from selenium.webdriver.support import expected_conditions as EC

from selenium.common.exceptions import TimeoutException

from selenium.webdriver.common.action_chains import ActionChains
import time

os.environ["SE_OFFLINE"] = "true"

# Telemarketer account credentials

EMAIL = "mallariibrahim04@gmail.com"
PASSWORD = "ABCabc123!"

# Lead to update

LEAD_NAME = "Peak Fitness Club Demo 100"

# Fields cleared one at a time (label, form field name), in test case order.
# NOTE: "remarks" is included because the test case expects an error for it.
CLEAR_FIELDS = [
    ("Name", "name"),
    ("Phone Number", "phonenumber"),
    ("Street Address", "streetaddress"),
    ("City", "city"),
    ("Postcode", "postcode"),
    ("Email Address", "emailaddress"),
    ("Remarks", "remarks"),
]

# Locators that depend on the app's markup. Adjust here if a step times out.
LEAD_ROW_XPATH = (
    f"//*[(self::tr or @role='row')][.//*[normalize-space()='{LEAD_NAME}']]"
)

VIEW_ICON_XPATH = (
    ".//button[@aria-label='View' or @title='View' or .//*[@data-testid='VisibilityIcon']]"
)

EDIT_ICON_XPATH = (
    ".//button[@aria-label='Edit' or @title='Edit' or .//*[@data-testid='EditIcon']]"
)

UPDATE_BUTTON_XPATH = "//button[normalize-space()='Update']"

# Success toast text (matched case-insensitively on the word "updated").
UPDATE_SUCCESS_XPATH = (
    "//*[not(*)][contains(translate(normalize-space(), "
    "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'updated')]"
)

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

# Fields that were accepted even though they were cleared.
failed_fields = []

# Original lead details, read from the Update Lead form.
original_values = {}


def open_leads_page():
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

    wait.until(EC.visibility_of_element_located((By.XPATH, LEAD_ROW_XPATH)))


def open_update_form():
    # Close any dialog that is still open, then go back to the Leads page.
    ActionChains(driver).send_keys(Keys.ESCAPE).perform()

    open_leads_page()

    lead_row = wait.until(
        EC.visibility_of_element_located((By.XPATH, LEAD_ROW_XPATH))
    )

    edit_icon = lead_row.find_element(By.XPATH, EDIT_ICON_XPATH)
    edit_icon.click()

    wait.until(EC.visibility_of_element_located((By.NAME, "name")))


def clear_field(field):
    # send_keys is used because clear() does not update React inputs.
    field.click()
    field.send_keys(Keys.CONTROL, "a")
    field.send_keys(Keys.BACKSPACE)


def update_was_accepted():
    # The system shows an "updated" message only when the lead is saved.
    try:
        WebDriverWait(driver, 2).until(EC.visibility_of_element_located(
            (By.XPATH, "//*[contains(normalize-space(), 'Updating, please wait...')]")))
        save_started = True
    except TimeoutException:
        save_started = False

    accepted = False
    if save_started:
        try:
            WebDriverWait(driver, 60).until(
                EC.visibility_of_element_located(
                    (By.XPATH, "//*[normalize-space()='Update Successfully!']")))
            accepted = True
        except TimeoutException:
            accepted = False
            pass

    if accepted:
        raise Exception(f"[Bug] Iteration: ACCEPTED.")


try:
    print("Test Case TC-SORTR-10")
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
    # STEP 7: OPEN THE UPDATE LEAD FORM
    # ==========================================

    print("Opening Update Lead form...")

    open_update_form()

    print("[PASS] Update Lead form is open.")

    # Save the original details so they can be compared in the last step.
    for label, field_name in CLEAR_FIELDS:
        field = driver.find_element(By.NAME, field_name)
        original_values[label] = field.get_attribute("value")

    print("Original lead details saved.")

    # ==========================================
    # STEPS 8-14: CLEAR ONE FIELD AND CLICK UPDATE
    # ==========================================

    for label, field_name in CLEAR_FIELDS:
        print("-----------------------------------")
        print(f"Scenario: {label} cleared")

        # Reopen the form so only this field is cleared.
        open_update_form()

        field = wait.until(EC.visibility_of_element_located((By.NAME, field_name)))

        clear_field(field)

        print(f"{label} cleared.")

        update_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, UPDATE_BUTTON_XPATH))
        )

        update_button.click()

        print("Update button clicked.")

        if update_was_accepted():
            print(f"[FAIL] {label} is blank but the lead was updated.")
            failed_fields.append(label)
        else:
            print(f"[PASS] Error shown. {label} was not updated.")

    # ==========================================
    # STEP 15: RE-OPEN THE LEAD
    # ==========================================

    print("-----------------------------------")
    print("Re-opening the lead...")

    ActionChains(driver).send_keys(Keys.ESCAPE).perform()

    open_leads_page()

    lead_row = wait.until(
        EC.visibility_of_element_located((By.XPATH, LEAD_ROW_XPATH))
    )

    view_icon = lead_row.find_element(By.XPATH, VIEW_ICON_XPATH)

    view_icon.click()

    print("Lead opened.")

    # ==========================================
    # STEP 16: VERIFY THE ORIGINAL DETAILS ARE UNCHANGED
    # ==========================================

    changed_details = []

    for label, value in original_values.items():
        if not value:
            continue

        found = driver.find_elements(
            By.XPATH, f"//*[contains(normalize-space(), '{value}')]"
        )

        if not found:
            changed_details.append(label)

    print("-----------------------------------")

    if changed_details:
        print("[FAIL] Original details were changed: " + ", ".join(changed_details))
        failed_fields.append("Original details")
    else:
        print("[PASS] Original details are unchanged.")

    # ==========================================
    # FINAL RESULT
    # ==========================================

    print("-----------------------------------")

    if failed_fields:
        print("TEST TC-SORTR-10 FAILED")
        print("Update validation missing or incorrect for: " + ", ".join(failed_fields))
    else:
        print("TEST TC-SORTR-10 PASSED - Cleared required fields block the update!")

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