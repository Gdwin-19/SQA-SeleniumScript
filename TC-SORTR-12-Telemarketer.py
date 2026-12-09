
import os

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from selenium.common.exceptions import (
    TimeoutException,
    ElementClickInterceptedException,
    NoSuchElementException,
)

os.environ["SE_OFFLINE"] = "true"

# ==========================================
# TEST DATA
# ==========================================

EMAIL = "mallariibrahim04@gmail.com"
PASSWORD = "ABCabc123!"

WEBSITE = "https://automaticleaddistribution.onrender.com/"

LEAD_NAME = "Northview Learning Centre Demo 088"

EXPECTED_RECIPIENT = "lead088@demo-business088.example"

SUBJECT = (
    "Congratulations! You're Eligible for a Free Hot Water System Upgrade"
)

PLACEHOLDER_VALUES = {
    "[Customer's Name]": "Ivan Soriano",
    "[Your Contact Information]": "1300 000 000",
    "[Your Website URL]": "https://example.com",
    "[Telemarketer Name]": "BSIT 3D",
}

EMAIL_MODAL_XPATH = "//*[normalize-space()='Send An Email']"

RECIPIENT_FIELD_XPATH = (
    f"//input[@value='{EXPECTED_RECIPIENT}']"
)

TEXT_AREA_XPATH = "//textarea[@name='text']"

SEND_BUTTON_XPATH = (
    "//button[@type='submit' and normalize-space()='Send']"
)

SUCCESS_XPATH = (
    "//*[contains(translate(normalize-space(.),"
    "'ABCDEFGHIJKLMNOPQRSTUVWXYZ',"
    "'abcdefghijklmnopqrstuvwxyz'),"
    "'email sent') or "
    "contains(translate(normalize-space(.),"
    "'ABCDEFGHIJKLMNOPQRSTUVWXYZ',"
    "'abcdefghijklmnopqrstuvwxyz'),"
    "'successfully sent')]"
)

# ==========================================
# STEP 1: OPEN CHROME
# ==========================================

options = webdriver.ChromeOptions()

options.add_argument("--start-maximized")
options.add_argument("--force-device-scale-factor=0.8")

driver = webdriver.Chrome(options=options)

wait = WebDriverWait(driver, 60)
short_wait = WebDriverWait(driver, 15)

test_passed = False
submission_confirmed = False

# ==========================================
# HELPER FUNCTIONS
# ==========================================

def clear_field(field):

    field.click()
    field.send_keys(Keys.CONTROL, "a")
    field.send_keys(Keys.BACKSPACE)


def safe_click(element):

    driver.execute_script(
        "arguments[0].scrollIntoView("
        "{block:'center', inline:'center'});",
        element
    )

    wait.until(
        lambda d: element.is_displayed()
        and element.is_enabled()
    )

    try:

        element.click()

    except ElementClickInterceptedException:

        driver.execute_script(
            "arguments[0].click();",
            element
        )


def select_subject(subject):

    subject_dropdown = wait.until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                "//*[normalize-space()='Subject']"
                "/ancestor::div[contains(@class,'MuiFormControl-root')]"
                "//*[self::div or self::input]"
                "[@role='combobox' or @aria-haspopup='listbox']"
            )
        )
    )

    safe_click(subject_dropdown)

    option_xpath = (
        "//*[@role='option' and normalize-space(.)="
        "concat('Congratulations! You', \"'\", "
        "'re Eligible for a Free Hot Water System Upgrade')]"
    )

    subject_option = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, option_xpath)
        )
    )

    safe_click(subject_option)


def find_email_button(target_row):

    email_button = None

    # First: Find the email icon inside the target row.

    try:

        icon = target_row.find_element(
            By.CSS_SELECTOR,
            'svg[data-testid="AttachEmailIcon"]'
        )

        email_button = icon.find_element(
            By.XPATH,
            "./ancestor::button[1]"
        )

    except NoSuchElementException:

        print("Email icon not found inside target row.")
        print("Searching globally...")

    # Fallback: Search globally using recipient text.

    if email_button is None:

        icons = wait.until(
            EC.presence_of_all_elements_located(
                (
                    By.CSS_SELECTOR,
                    'svg[data-testid="AttachEmailIcon"]'
                )
            )
        )

        print("Email icons found:", len(icons))

        for icon in icons:

            try:

                candidate = icon.find_element(
                    By.XPATH,
                    "./ancestor::button[1]"
                )

            except NoSuchElementException:

                try:

                    candidate = icon.find_element(
                        By.XPATH,
                        "./ancestor::a[1]"
                    )

                except NoSuchElementException:
                    continue

            surrounding_html = driver.execute_script(
                """
                let element = arguments[0];
                const recipient = arguments[1];

                for (let i = 0; i < 10 && element; i++) {

                    if (
                        (element.innerText || "").includes(recipient)
                    ) {
                        return element.outerHTML;
                    }

                    element = element.parentElement;
                }

                return "";
                """,
                candidate,
                EXPECTED_RECIPIENT
            )

            if surrounding_html:

                email_button = candidate
                break

    if email_button is None:

        raise Exception(
            "Could not identify the Email button "
            "for the target lead."
        )

    return email_button


# ==========================================
# MAIN TEST
# ==========================================

try:

    print("Test Case TC-SORTR-12")
    print("------------------------------------------")

    # ==========================================
    # STEP 2: OPEN APPLICATION
    # ==========================================

    print("\nStep 1: Opening application...")

    driver.get(WEBSITE)

    print("[PASS] Website opened.")

    # ==========================================
    # STEP 3: LOGIN
    # ==========================================

    print("\nStep 2: Logging in...")

    email_field = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, 'input[type="email"]')
        )
    )

    email_field.send_keys(EMAIL)

    password_field = wait.until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, 'input[type="password"]')
        )
    )

    password_field.send_keys(PASSWORD)

    login_button = wait.until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                "//button[normalize-space()='Log In']"
            )
        )
    )

    safe_click(login_button)

    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[normalize-space()='DASHBOARD']")
        )
    )

    print("[PASS] Login successful.")

    # ==========================================
    # STEP 4: OPEN LEADS PAGE
    # ==========================================

    print("\nStep 3: Opening Leads page...")

    leads_link = wait.until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                "//*[normalize-space()='Leads']"
            )
        )
    )

    safe_click(leads_link)

    wait.until(
        EC.visibility_of_element_located(
            (
                By.XPATH,
                "//*[normalize-space()='ASSIGNED LEADS']"
            )
        )
    )

    print("[PASS] Leads page opened.")

    # ==========================================
    # STEP 5: SEARCH TARGET LEAD
    # ==========================================

    print("\nStep 4: Searching for target lead...")

    search_box = wait.until(
        EC.visibility_of_element_located(
            (
                By.CSS_SELECTOR,
                'input[placeholder="Search"]'
            )
        )
    )

    clear_field(search_box)

    search_box.send_keys(LEAD_NAME)

    target_row_xpath = (
        "//*[@role='row' and "
        f".//*[normalize-space()='{LEAD_NAME}']]"
    )

    target_row = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, target_row_xpath)
        )
    )

    print("[PASS] Target lead found:", LEAD_NAME)

    # ==========================================
    # STEP 6: VERIFY LEAD RECIPIENT
    # ==========================================

    print("\nStep 5: Verifying lead recipient...")

    if EXPECTED_RECIPIENT.lower() not in target_row.text.lower():

        raise Exception(
            "Recipient mismatch. Expected: "
            + EXPECTED_RECIPIENT
            + ". Email was not sent."
        )

    print("[PASS] Recipient verified:", EXPECTED_RECIPIENT)

    # ==========================================
    # STEP 7: LOCATE EMAIL ICON
    # ==========================================

    print("\nStep 6: Locating Email icon...")

    email_button = find_email_button(target_row)

    print("[PASS] Email button located.")

    # ==========================================
    # STEP 8: CLICK EMAIL ICON
    # ==========================================

    print("\nStep 7: Clicking Email icon...")

    safe_click(email_button)

    print("[PASS] Email icon clicked.")

    # ==========================================
    # STEP 9: WAIT FOR EMAIL MODAL
    # ==========================================

    print("\nStep 8: Waiting for Send An Email modal...")

    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, EMAIL_MODAL_XPATH)
        )
    )

    print("[PASS] Send An Email modal opened.")

    # ==========================================
    # STEP 10: VERIFY MODAL RECIPIENT
    # ==========================================

    print("\nStep 9: Verifying modal recipient...")

    recipient_field = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, RECIPIENT_FIELD_XPATH)
        )
    )

    actual_recipient = recipient_field.get_attribute("value")

    if actual_recipient != EXPECTED_RECIPIENT:

        raise Exception(
            "Modal recipient mismatch. Email was not sent."
        )

    print("[PASS] Modal recipient verified.")

    # ==========================================
    # STEP 11: SELECT SUBJECT TEMPLATE
    # ==========================================

    print("\nStep 10: Selecting subject template...")

    select_subject(SUBJECT)

    print("[PASS] Subject template selected.")

    # ==========================================
    # STEP 12: WAIT FOR TEMPLATE TEXT
    # ==========================================

    print("\nStep 11: Waiting for email template...")

    text_area = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, TEXT_AREA_XPATH)
        )
    )

    wait.until(
        lambda d: bool(
            d.find_element(
                By.XPATH,
                TEXT_AREA_XPATH
            ).get_attribute("value").strip()
        )
    )

    text_area = driver.find_element(
        By.XPATH,
        TEXT_AREA_XPATH
    )

    message_text = text_area.get_attribute("value") or ""

    print("[PASS] Email template populated.")

    # ==========================================
    # STEP 13: REPLACE PLACEHOLDERS
    # ==========================================

    print("\nStep 12: Replacing email placeholders...")

    updated_message = message_text

    for placeholder, replacement in PLACEHOLDER_VALUES.items():

        updated_message = updated_message.replace(
            placeholder,
            replacement
        )

    print("[PASS] Placeholder replacement completed.")

    # ==========================================
    # STEP 14: UPDATE EMAIL MESSAGE
    # ==========================================

    print("\nStep 13: Updating email message...")

    text_area = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, TEXT_AREA_XPATH)
        )
    )

    clear_field(text_area)

    text_area.send_keys(updated_message)

    print("[PASS] Email message updated.")

    # ==========================================
    # STEP 15: LOCATE SEND BUTTON
    # ==========================================

    print("\nStep 14: Locating Send button...")

    send_button = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, SEND_BUTTON_XPATH)
        )
    )

    print("[PASS] Send button located.")

    # ==========================================
    # STEP 16: FINAL RECIPIENT VALIDATION
    # ==========================================

    print("\nStep 15: Performing final validation...")

    final_recipient = driver.find_element(
        By.XPATH,
        RECIPIENT_FIELD_XPATH
    ).get_attribute("value")

    if final_recipient != EXPECTED_RECIPIENT:

        raise Exception(
            "Final recipient verification failed. "
            "Email was not sent."
        )

    print("[PASS] Final recipient verified.")

    print("Recipient:", final_recipient)
    print("Subject:", SUBJECT)

    # ==========================================
    # STEP 17: SEND EMAIL
    # ==========================================

    print("\nStep 16: Sending email...")

    send_button = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, SEND_BUTTON_XPATH)
        )
    )

    safe_click(send_button)

    print("Send button clicked.")

    # ==========================================
    # STEP 18: VERIFY EMAIL SUBMISSION
    # ==========================================

    print("\nStep 17: Verifying email submission...")

    try:

        confirmation = short_wait.until(
            EC.visibility_of_element_located(
                (By.XPATH, SUCCESS_XPATH)
            )
        )

        submission_confirmed = True

        print("[PASS] Email submission confirmation detected.")

        print("Confirmation:", confirmation.text)

    except TimeoutException:

        print("[WARNING] No recognizable success message detected.")

        print("Email submission was not confirmed.")

    # ==========================================
    # FINAL RESULT
    # ==========================================

    print("\n==========================================")

    if submission_confirmed:

        test_passed = True

        print("TEST TC-SORTR-12 PASSED")

        print("Login successful.")
        print("Target lead found.")
        print("Recipient verified.")
        print("Email modal opened.")
        print("Subject template selected.")
        print("Email template populated.")
        print("Placeholders replaced.")
        print("Email submission confirmed.")

    else:

        print("TEST TC-SORTR-12 INCOMPLETE")

        print("Email sending was attempted.")
        print("Submission confirmation was not detected.")

    print("==========================================")

except TimeoutException:

    print("\n------------------------------------------")
    print("TEST TC-SORTR-12 FAILED")
    print("------------------------------------------")

    print("A required element did not appear in time.")
    print("Current URL:", driver.current_url)
    print("Check the last printed step.")

    print("------------------------------------------")

except Exception as error:

    print("\n------------------------------------------")
    print("TEST TC-SORTR-12 FAILED")
    print("------------------------------------------")

    print("Error type:", type(error).__name__)
    print("Error details:", error)

    print("------------------------------------------")

finally:

    input("\nPress Enter to close the browser...")

    driver.quit()
