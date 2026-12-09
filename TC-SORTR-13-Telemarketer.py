import os
import platform
import time
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import (
    TimeoutException,
    ElementClickInterceptedException,
)

os.environ["SE_OFFLINE"] = "true"
MOD = Keys.COMMAND if platform.system() == "Darwin" else Keys.CONTROL

# Telemarketer account credentials
EMAIL = "mallariibrahim04@gmail.com"
PASSWORD = "ABCabc123!"

WEBSITE = "https://automaticleaddistribution.onrender.com/"

# TEST DATA
LEAD_NAME = "Northview Learning Centre Demo 088"

SUBJECT = (
    "Congratulations! You're Eligible for a Free Hot Water System Upgrade"
)

BODY_TEXT = "Hello, checking in."

EXPECTED_ERROR = "Please complete the following required fields:"

# Each scenario: (description, select subject?, body text)
# body text None = leave the auto-filled/blank body cleared
SCENARIOS = [
    ("Subject and Message Body blank", False, None),
    ("Subject blank, Message Body filled", False, BODY_TEXT),
    ("Subject selected, Message Body cleared", True, None),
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
short_wait = WebDriverWait(driver, 10)


def clear(field):
    field.click()
    field.send_keys(MOD + "a")
    field.send_keys(Keys.BACKSPACE)


def get_email_count():
    wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, ".MuiTablePagination-displayedRows, .MuiDataGrid-overlay")
        )
    )
    # Allow the table to finish loading
    time.sleep(2)

    footers = driver.find_elements(By.CSS_SELECTOR, ".MuiTablePagination-displayedRows")
    if footers:
        match = re.search(r"of\s+(?:more than\s+)?(\d+)", footers[0].text)
        if match:
            return int(match.group(1))

    return len(driver.find_elements(By.CSS_SELECTOR, 'div[role="row"][data-rowindex]'))


try:
    print("Test Case TC-SORTR-13")
    print("-----------------------------------")

    # ==========================================
    # STEP 2: OPEN APPLICATION
    # ==========================================

    print("Step 1: Opening application...")
    driver.get(WEBSITE)

    # ==========================================
    # STEP 3: LOG IN
    # ==========================================

    print("Step 2: Logging in...")

    wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, 'input[type="email"]'))
    ).send_keys(EMAIL)

    driver.find_element(By.CSS_SELECTOR, 'input[type="password"]').send_keys(PASSWORD)

    driver.find_element(By.XPATH, "//button[normalize-space()='Log In']").click()

    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[normalize-space()='DASHBOARD']")
        )
    )

    print("TEST PASSED: Login successful.")

    # ==========================================
    # STEP 4: RECORD CURRENT EMAIL COUNT
    # ==========================================

    print("Step 3: Recording current email count...")

    wait.until(
        EC.element_to_be_clickable((By.XPATH, "//*[normalize-space()='Emails']"))
    ).click()

    emails_before = get_email_count()
    print("Emails before test:", emails_before)

    # ==========================================
    # STEP 5: OPEN LEADS PAGE
    # ==========================================

    print("Step 4: Opening Leads page...")

    leads_link = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//*[normalize-space()='Leads']"))
    )

    leads_link.click()

    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[normalize-space()='ASSIGNED LEADS']")
        )
    )

    print("Leads page opened.")

    # ==========================================
    # STEP 6: SEARCH FOR TARGET LEAD
    # ==========================================

    print("Step 5: Searching for target lead...")

    search_box = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, 'input[placeholder="Search"]')
        )
    )

    search_box.clear()
    search_box.send_keys(LEAD_NAME)

    target_row_xpath = "//*[@role='row' and " f".//*[normalize-space()='{LEAD_NAME}']]"

    target_row = wait.until(
        EC.visibility_of_element_located((By.XPATH, target_row_xpath))
    )

    print("TEST PASSED: Target lead found.")

    # ==========================================
    # STEP 7: LOCATE EMAIL ICON
    # ==========================================

    print("Step 6: Locating email icon...")

    icon = target_row.find_element(
        By.CSS_SELECTOR, 'svg[data-testid="AttachEmailIcon"]'
    )
    email_button = icon.find_element(By.XPATH, "./ancestor::button[1]")

    print("Email icon found.")

    for i, (description, select_subject, body_text) in enumerate(SCENARIOS):
        print()
        print(f"Scenario {i + 1}: {description}")

        # ==========================================
        # STEP 8: CLICK EMAIL ICON (TC STEP 1)
        # ==========================================

        driver.execute_script(
            "arguments[0].scrollIntoView(" "{block: 'center', inline: 'center'});",
            email_button,
        )
        wait.until(lambda d: email_button.is_displayed() and email_button.is_enabled())
        try:
            email_button.click()
        except ElementClickInterceptedException:
            driver.execute_script("arguments[0].click();", email_button)

        # ==========================================
        # STEP 9: WAIT FOR EMAIL MODAL
        # ==========================================

        # Known bug: clicking the icon may log the user out instead.
        wait.until(
            EC.any_of(
                EC.visibility_of_element_located(
                    (By.XPATH, "//*[normalize-space()='Send An Email']")
                ),
                EC.visibility_of_element_located(
                    (By.XPATH, "//button[normalize-space()='Log In']")
                ),
            )
        )

        if driver.find_elements(By.XPATH, "//button[normalize-space()='Log In']"):
            raise Exception(
                "[Bug] Clicking the Email icon redirected to the Log In page. "
                "Send An Email window did not open."
            )

        # ==========================================
        # STEP 10: VERIFY FROM AND TO ADDRESSES
        # ==========================================

        from_field = wait.until(
            EC.visibility_of_element_located((By.XPATH, "//input[@name='from']"))
        )
        to_field = wait.until(
            EC.visibility_of_element_located((By.XPATH, "//input[@name='to']"))
        )

        from_value = from_field.get_attribute("value") or ""
        to_value = to_field.get_attribute("value") or ""

        if not from_value.strip() or not to_value.strip():
            raise Exception("Send An Email window does not show the From and To addresses.")

        print("Send An Email window opened.")
        print("From:", from_value)
        print("To:", to_value)

        text_area_xpath = "//textarea[@name='text']"

        # ==========================================
        # STEP 11: SELECT SUBJECT TEMPLATE (TC STEP 4 ONLY)
        # ==========================================

        if select_subject:
            subject_dropdown = wait.until(
                EC.element_to_be_clickable(
                    (
                        By.XPATH,
                        "//*[normalize-space()='Subject']"
                        "/ancestor::div[contains(@class,'MuiFormControl-root')]"
                        "//*[self::div or self::input]"
                        "[@role='combobox' or @aria-haspopup='listbox']",
                    )
                )
            )
            subject_dropdown.click()

            # Double quotes handle the apostrophe in "You're" safely.
            subject_option_xpath = (
                f'//*[@role="option" and normalize-space(.)="{SUBJECT}"]'
            )
            wait.until(
                EC.element_to_be_clickable((By.XPATH, subject_option_xpath))
            ).click()

            print("Subject selected:", SUBJECT)

            # Wait for the template text to auto-fill
            wait.until(
                lambda d: bool(
                    d.find_element(By.XPATH, text_area_xpath).get_attribute("value").strip()
                )
            )
            print("Message Body auto-filled from template.")
        else:
            print("Subject left unselected.")

        # ==========================================
        # STEP 12: SET MESSAGE BODY
        # ==========================================

        text_area = wait.until(
            EC.visibility_of_element_located((By.XPATH, text_area_xpath))
        )
        clear(text_area)

        if body_text:
            text_area.send_keys(body_text)
            print("Message Body entered:", body_text)
        else:
            if (text_area.get_attribute("value") or "").strip():
                raise Exception("Message Body could not be cleared.")
            print("Message Body left blank.")

        # ==========================================
        # STEP 13: CLICK SEND
        # ==========================================

        send_button_xpath = "//button[@type='submit' and normalize-space()='Send']"
        send_button = short_wait.until(
            EC.element_to_be_clickable((By.XPATH, send_button_xpath))
        )
        driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", send_button
        )

        try:
            send_button.click()
        except Exception:
            send_button = driver.find_element(By.XPATH, send_button_xpath)
            driver.execute_script("arguments[0].click();", send_button)

        print("Send button clicked.")

        # ==========================================
        # STEP 14: VERIFY VALIDATION ERROR
        # ==========================================

        print("Verifying email rejection...")

        try:
            error_message = WebDriverWait(driver, 5).until(
                EC.visibility_of_element_located(
                    (By.XPATH, f"//*[contains(normalize-space(.), \"{EXPECTED_ERROR}\")]")
                )
            )
            print("Validation error detected.")
            print("Error shown:", error_message.text)
            print(f"Scenario {i + 1} passed.")
            time.sleep(1)

        except TimeoutException:
            raise Exception(
                f"[Bug] Validation error was not detected in scenario {i + 1}. "
                "Email might have been accepted."
            )

        # Close the modal before the next scenario
        ActionChains(driver).send_keys(Keys.ESCAPE).perform()
        wait.until(
            EC.invisibility_of_element_located(
                (By.XPATH, "//*[normalize-space()='Send An Email']")
            )
        )

    # ==========================================
    # STEP 15: VERIFY NO NEW EMAIL (TC STEP 5)
    # ==========================================

    print()
    print("Step 7: Opening Emails page...")

    wait.until(
        EC.element_to_be_clickable((By.XPATH, "//*[normalize-space()='Emails']"))
    ).click()

    emails_after = get_email_count()
    print("Emails after test:", emails_after)

    if emails_after != emails_before:
        raise Exception(
            f"[Bug] A new email was recorded. Before: {emails_before}, After: {emails_after}"
        )

    print("TEST PASSED: No new email was recorded.")

    # ==========================================
    # STEP 16: FINAL SUMMARY
    # ==========================================

    print("------------------------------------------")
    print("TEST TC-SORTR-13 PASSED")
    print("Login successful.")
    print("Target lead found.")
    print("Send An Email window opened with From and To addresses.")
    print("Validation error shown for all blank-field scenarios.")
    print("No new email was recorded.")
    print("------------------------------------------")

except TimeoutException:
    print()
    print("------------------------------------------")
    print("TEST TC-SORTR-13 FAILED")
    print("------------------------------------------")
    print("A required element did not appear in time.")
    print("Current URL:", driver.current_url)
    print("Check the last printed step for the failure.")
    print("------------------------------------------")

except Exception as error:
    print()
    print("------------------------------------------")
    print("TEST TC-SORTR-13 FAILED")
    print("------------------------------------------")
    print("Error type:", type(error).__name__)
    print("Error details:", error)
    print("------------------------------------------")

finally:
    input("Press Enter to close the browser...")
    driver.quit()