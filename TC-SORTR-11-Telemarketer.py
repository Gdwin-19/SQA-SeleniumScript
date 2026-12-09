
import os
import platform
import time

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from selenium.common.exceptions import (
    TimeoutException,
    ElementClickInterceptedException,
    StaleElementReferenceException,
)

# ==========================================
# ENVIRONMENT CONFIGURATION
# ==========================================

os.environ["SE_OFFLINE"] = "true"

MOD = Keys.COMMAND if platform.system() == "Darwin" else Keys.CONTROL

# ==========================================
# TELEMARKETER ACCOUNT CREDENTIALS
# ==========================================

EMAIL = "janjan@gmail.com"
PASSWORD = "Janjan123."

WEBSITE = "https://automaticleaddistribution.onrender.com/"

# ==========================================
# LEAD DETAILS
# ==========================================

PHONE_NUMBER = "61269310073"

LEAD_CALL_DISPOSITION = "Warm Lead"

NEW_REMARK_PREFIX = "Auto-test"

# ==========================================
# BATCH CONFIGURATION
# ==========================================

BATCH_SIZE = 10

# ==========================================
# LOCATORS
# ==========================================

LEAD_ROW_CSS = 'div[role="row"][data-rowindex]'

MODAL_SELECTOR = (
    '.MuiModal-root:not(.MuiPopover-root) [role="combobox"]'
)

EDIT_BUTTON_XPATH = (
    ".//*[@data-testid='EditIcon']"
    "/ancestor::*[self::button or @role='button'][1]"
)

UPDATE_SUCCESS_XPATH = (
    "//*[normalize-space()='Update Successfully!']"
)

# ==========================================
# STEP 1: OPEN CHROME
# ==========================================

options = webdriver.ChromeOptions()

options.add_argument("--start-maximized")
options.add_argument("--force-device-scale-factor=0.8")

driver = webdriver.Chrome(options=options)

wait = WebDriverWait(driver, 60)
short_wait = WebDriverWait(driver, 10)


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def clear(field):

    field.click()
    field.send_keys(MOD + "a")
    field.send_keys(Keys.BACKSPACE)


def open_leads_page():

    leads_link = wait.until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                "//*[normalize-space()='Leads']"
            )
        )
    )

    leads_link.click()

    wait.until(
        EC.visibility_of_element_located(
            (
                By.XPATH,
                "//*[normalize-space()='ASSIGNED LEADS']"
            )
        )
    )

    wait.until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, LEAD_ROW_CSS)
        )
    )


def get_lead_ids():

    rows = driver.find_elements(
        By.CSS_SELECTOR,
        LEAD_ROW_CSS
    )

    lead_ids = []

    for row in rows:

        lead_id = row.get_attribute("data-id")

        if lead_id:
            lead_ids.append(lead_id)

    return lead_ids


def get_second_combobox(d):

    elements = d.find_elements(
        By.CSS_SELECTOR,
        MODAL_SELECTOR
    )

    return elements[1] if len(elements) > 1 else False


def select_disposition():

    disposition_dropdown = wait.until(
        get_second_combobox
    )

    wait.until(
        EC.element_to_be_clickable(
            disposition_dropdown
        )
    ).click()

    option_locator = (
        By.CSS_SELECTOR,
        f'li[role="option"][data-value="{LEAD_CALL_DISPOSITION}"]'
    )

    option = wait.until(
        EC.visibility_of_element_located(
            option_locator
        )
    )

    driver.execute_script(
        "arguments[0].scrollIntoView({block:'center'});",
        option
    )

    try:

        wait.until(
            EC.element_to_be_clickable(option_locator)
        ).click()

    except ElementClickInterceptedException:

        disposition_dropdown.send_keys(
            LEAD_CALL_DISPOSITION
        )

        disposition_dropdown.send_keys(Keys.ENTER)

    wait.until(
        lambda d: (
            LEAD_CALL_DISPOSITION in [
                element.get_attribute("data-value")
                for element in d.find_elements(
                    By.CSS_SELECTOR,
                    '[role="option"][aria-selected="true"]'
                )
            ]
            or LEAD_CALL_DISPOSITION in [
                element.get_attribute("value")
                for element in d.find_elements(
                    By.CSS_SELECTOR,
                    '[role="combobox"]'
                )
            ]
            or any(
                LEAD_CALL_DISPOSITION in (element.text or "")
                for element in d.find_elements(
                    By.CSS_SELECTOR,
                    '[role="combobox"]'
                )
            )
        )
    )


def update_lead(lead_id, index):

    new_remark = f"{NEW_REMARK_PREFIX} {lead_id}"

    print(
        f"Updating lead {index + 1}: {lead_id}"
    )

    # Find the lead row.

    row = wait.until(
        EC.presence_of_element_located(
            (
                By.CSS_SELECTOR,
                f'div[role="row"][data-id="{lead_id}"]'
            )
        )
    )

    driver.execute_script(
        "arguments[0].scrollIntoView({block:'center'});",
        row
    )

    # Click Edit.

    edit_button = row.find_element(
        By.XPATH,
        EDIT_BUTTON_XPATH
    )

    try:

        edit_button.click()

    except ElementClickInterceptedException:

        driver.execute_script(
            "arguments[0].click();",
            edit_button
        )

    # Select call disposition.

    select_disposition()

    # Replace phone number.

    phone_field = wait.until(
        EC.visibility_of_element_located(
            (By.NAME, "phonenumber")
        )
    )

    clear(phone_field)

    phone_field.send_keys(PHONE_NUMBER)

    # Update remarks.

    remarks_field = wait.until(
        EC.visibility_of_element_located(
            (By.NAME, "remarks")
        )
    )

    clear(remarks_field)

    remarks_field.send_keys(new_remark)

    # Submit update.

    submit_button = wait.until(
        EC.element_to_be_clickable(
            (
                By.CSS_SELECTOR,
                'button[type="submit"]'
            )
        )
    )

    submit_button.click()

    # Verify successful update.

    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, UPDATE_SUCCESS_XPATH)
        )
    )

    print(
        f"[PASS] Lead {lead_id} updated successfully."
    )

    time.sleep(2)

    return True


def wait_for_new_batch(old_batch):

    print(
        "Waiting for the next batch of assigned leads..."
    )

    def new_batch_available(d):

        try:

            current_ids = get_lead_ids()

            return (
                len(current_ids) == BATCH_SIZE
                and not set(current_ids).intersection(
                    set(old_batch)
                )
            )

        except StaleElementReferenceException:

            return False

    try:

        wait.until(new_batch_available)

        return True

    except TimeoutException:

        return False


# ==========================================
# MAIN TEST EXECUTION
# ==========================================

try:

    print("Test Case TC-SORTR-11")
    print("-----------------------------------")

    # ==========================================
    # STEP 2: OPEN WEBSITE
    # ==========================================

    print("Step 1: Opening application...")

    driver.get(WEBSITE)

    print("Website opened.")

    # ==========================================
    # STEP 3: ENTER EMAIL
    # ==========================================

    print("Step 2: Entering email...")

    email_field = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, 'input[type="email"]')
        )
    )

    email_field.send_keys(EMAIL)

    # ==========================================
    # STEP 4: ENTER PASSWORD
    # ==========================================

    password_field = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, 'input[type="password"]')
        )
    )

    password_field.send_keys(PASSWORD)

    # ==========================================
    # STEP 5: LOGIN
    # ==========================================

    login_button = wait.until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                "//button[normalize-space()='Log In']"
            )
        )
    )

    login_button.click()

    # ==========================================
    # STEP 6: VERIFY LOGIN
    # ==========================================

    wait.until(
        EC.visibility_of_element_located(
            (
                By.XPATH,
                "//*[normalize-space()='DASHBOARD']"
            )
        )
    )

    print("[PASS] Login successful.")

    # ==========================================
    # STEP 7: OPEN LEADS PAGE
    # ==========================================

    print("Step 3: Opening Leads page...")

    open_leads_page()

    print("Leads page opened.")

    # ==========================================
    # STEP 8: GET ORIGINAL BATCH
    # ==========================================

    print("Step 4: Checking assigned leads...")

    old_batch = get_lead_ids()

    print(
        f"Current assigned leads: {len(old_batch)}"
    )

    if len(old_batch) != BATCH_SIZE:

        raise Exception(
            f"Expected {BATCH_SIZE} assigned leads, "
            f"but found {len(old_batch)}."
        )

    print("[PASS] Exactly 10 assigned leads detected.")

    print("Original batch:", old_batch)

    # ==========================================
    # STEP 9: UPDATE ALL 10 LEADS
    # ==========================================

    print("-----------------------------------")
    print("Step 5: Updating lead details...")

    updated_count = 0
    failed_leads = []

    for index, lead_id in enumerate(old_batch):

        try:

            update_lead(
                lead_id,
                index
            )

            updated_count += 1

        except Exception as error:

            print(
                f"[FAIL] Lead {lead_id} failed: {error}"
            )

            failed_leads.append(lead_id)

        # Reopen Leads page after each update.

        if index < len(old_batch) - 1:

            open_leads_page()

    print("-----------------------------------")

    step_8_passed = (
        updated_count == BATCH_SIZE
    )

    if step_8_passed:

        print(
            f"[PASS] All {BATCH_SIZE} leads updated."
        )

    else:

        print(
            f"[FAIL] Only {updated_count} "
            f"of {BATCH_SIZE} leads updated."
        )

        print("Failed leads:", failed_leads)

    # ==========================================
    # STEP 10: WAIT FOR NEW BATCH
    # ==========================================

    print("-----------------------------------")

    print("Step 6: Checking automatic distribution...")

    open_leads_page()

    new_batch_distributed = wait_for_new_batch(
        old_batch
    )

    new_batch = get_lead_ids()

    print("New batch:", new_batch)

    # ==========================================
    # STEP 11: VERIFY NEW BATCH
    # ==========================================

    print("-----------------------------------")

    step_9_passed = (
        new_batch_distributed
        and len(new_batch) == BATCH_SIZE
    )

    if step_9_passed:

        print(
            "[PASS] A new batch of 10 leads was distributed."
        )

    else:

        print(
            "[FAIL] A new batch of 10 leads "
            "was not detected."
        )

    # ==========================================
    # STEP 12: CHECK REPEATED LEADS
    # ==========================================

    repeated_leads = sorted(
        set(old_batch).intersection(
            set(new_batch)
        )
    )

    step_10_passed = (
        len(new_batch) == BATCH_SIZE
        and len(repeated_leads) == 0
    )

    if step_10_passed:

        print(
            "[PASS] New batch contains different leads."
        )

    else:

        print(
            "[FAIL] New batch contains repeated leads "
            "or has an incorrect count."
        )

        if repeated_leads:

            print(
                "Repeated leads:",
                repeated_leads
            )

    # ==========================================
    # FINAL TEST RESULT
    # ==========================================

    print("-----------------------------------")

    if (
        step_8_passed
        and step_9_passed
        and step_10_passed
    ):

        print(
            "TEST TC-SORTR-11 PASSED"
        )

        print(
            "All 10 leads updated successfully."
        )

        print(
            "Next batch distributed automatically."
        )

    else:

        print(
            "TEST TC-SORTR-11 FAILED"
        )

    print("-----------------------------------")

except TimeoutException:

    print("-----------------------------------")
    print("TEST TC-SORTR-11 FAILED")
    print("-----------------------------------")

    print(
        "A required element did not appear in time."
    )

    print(
        "Current URL:",
        driver.current_url
    )

    print("-----------------------------------")

except Exception as error:

    print("-----------------------------------")
    print("TEST TC-SORTR-11 FAILED")
    print("-----------------------------------")

    print(
        "Error type:",
        type(error).__name__
    )

    print(
        "Error details:",
        error
    )

    print("-----------------------------------")

finally:

    input(
        "\nPress Enter to close the browser..."
    )

    driver.quit()
