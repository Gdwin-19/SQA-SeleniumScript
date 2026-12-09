import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    ElementClickInterceptedException,
)
from selenium.webdriver.common.action_chains import ActionChains

# Chromagen login page
LOGIN_URL = "https://automaticleaddistribution.onrender.com"

# Team Leader account credentials (prerequisite: logged in as Team Leader)
EMAIL = "bsit3d@gmail.com"
PASSWORD = "ABCabc123!"

# New user details (Test Input from TC-SORTR-17)
FULL_NAME = "Jane Smith"
USER_EMAIL = "jane@sortr.com"
USER_PASSWORD = "Password123!"  # app rejects "password123!" as not strong enough
USER_ROLE = "Telemarketer"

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

try:
    print("Test Case TC-SORTR-17")
    print("Module: Team Leader")
    print("Description: Verify that a Team Leader can add new system users.")
    print("-----------------------------------")

    # ==========================================
    # PREREQUISITE: LOG IN AS TEAM LEADER
    # ==========================================

    # The site is hosted on Render, which can be asleep or answer the first
    # request with "Not Found". Reload until the login form is available.
    email_locator = (By.XPATH, "//input[@type='email' or @placeholder='Email']")

    for attempt in range(1, 6):
        driver.get(LOGIN_URL)
        try:
            WebDriverWait(driver, 30).until(
                EC.visibility_of_element_located(email_locator)
            )
            break
        except TimeoutException:
            print(f"Login form not shown (attempt {attempt}/5). Reloading...")
            time.sleep(10)
    print("Website opened.")

    email_field = wait.until(EC.visibility_of_element_located(email_locator))
    email_field.send_keys(EMAIL)
    print("Email entered.")

    password_field = wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//input[@type='password' or @placeholder='Password']")
        )
    )
    password_field.send_keys(PASSWORD)
    print("Password entered.")

    login_button = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Log In']"))
    )
    login_button.click()
    print("Log In button clicked.")

    wait.until(
        EC.visibility_of_element_located(
            (By.XPATH, "//*[normalize-space()='DASHBOARD']")
        )
    )
    print("Logged in as Team Leader.")

    # ==========================================
    # STEP 1 (TEST CASE): NAVIGATE TO CREATE NEW USER PAGE
    # Test Input: Menu: Add New User
    # ==========================================

    print("Opening Add New User page...")

    add_user_link = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//*[normalize-space()='Add New User']"))
    )
    add_user_link.click()

    # Expected: Create New User form is displayed.
    wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, 'button[type="submit"]'))
    )
    print("[PASS] Step 1: Create New User form is displayed.")

    # ==========================================
    # STEP 2: FILL OUT THE USER DETAILS AND ASSIGN A ROLE
    # ==========================================

    # Full Name
    name_field = wait.until(
        EC.visibility_of_element_located(
            (
                By.XPATH,
                "//input[@name='name' or @name='fullname' or @name='fullName'"
                " or contains(@placeholder,'Name')]",
            )
        )
    )
    name_field.send_keys(FULL_NAME)
    print("Full name entered.")

    # Email
    new_email_field = wait.until(
        EC.visibility_of_element_located(
            (
                By.XPATH,
                "//input[@type='email' or @name='email' or @name='emailaddress']",
            )
        )
    )
    new_email_field.send_keys(USER_EMAIL)
    print("User email entered.")

    # Password
    new_password_field = wait.until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, 'input[type="password"]'))
    )
    new_password_field.send_keys(USER_PASSWORD)
    print("User password entered.")

    # Role (Material UI dropdown)
    print(f"Selecting Role: {USER_ROLE}...")

    role_dropdown = wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, '[role="combobox"]'))
    )
    role_dropdown.click()

    role_locator = (
        By.XPATH,
        f"//li[@role='option'][normalize-space()='{USER_ROLE}'"
        f" or @data-value='{USER_ROLE}']",
    )

    role_option = wait.until(EC.visibility_of_element_located(role_locator))

    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", role_option)

    try:
        wait.until(EC.element_to_be_clickable(role_locator)).click()

    except ElementClickInterceptedException:
        print("Option click was intercepted. Trying keyboard selection...")

        role_dropdown = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, '[role="combobox"]'))
        )
        role_dropdown.click()
        role_dropdown.send_keys(USER_ROLE)
        role_dropdown.send_keys(Keys.ENTER)

    # Expected: Details are accepted (the selected role is shown in the field).
    wait.until(
        lambda d: any(
            USER_ROLE in (element.text or "")
            or USER_ROLE in (element.get_attribute("value") or "")
            for element in d.find_elements(By.CSS_SELECTOR, '[role="combobox"]')
        )
    )
    print(f"[PASS] Step 2: Details are accepted. Role selected: {USER_ROLE}.")

    # ==========================================
    # STEP 3: CLICK ADD NEW USER
    # ==========================================

    submit_button = wait.until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[type="submit"]'))
    )
    submit_button.click()
    print("Add New User button clicked.")

    # Stop with a clear message if the form shows a validation error.
    time.sleep(2)
    errors = driver.find_elements(
        By.XPATH, "//*[contains(normalize-space(), 'not strong enough')]"
    )
    if any(e.is_displayed() for e in errors):
        raise AssertionError("Form error: Password not strong enough")

    # Expected: User is created successfully.
    wait.until(
        EC.visibility_of_element_located(
            (
                By.XPATH,
                "//*[contains(translate(normalize-space(.),"
                " 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'),"
                " 'user') and (contains(translate(normalize-space(.),"
                " 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'),"
                " 'added') or contains(translate(normalize-space(.),"
                " 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'),"
                " 'created'))]",
            )
        )
    )
    print("[PASS] Step 3: User is created successfully.")
    ActionChains(driver).send_keys(Keys.ESCAPE).perform()

    # ==========================================
    # STEP 4: CHECK THE USERS LIST
    # Test Input: Menu: Users | Search: Jane Smith
    # ==========================================

    print("Opening Users page...")

    users_link = wait.until(
        EC.element_to_be_clickable(
            (
                By.XPATH,
                "//*[normalize-space()='Users']",
            )
        )
    )
    users_link.click()
    print("Users page opened.")

    print(f"Searching for '{FULL_NAME}'...")

    try:
        search_field = wait.until(
            EC.visibility_of_element_located(
                (
                    By.XPATH,
                    "//input[@type='search' or contains(@placeholder,'Search')"
                    " or contains(@placeholder,'search')]",
                )
            )
        )
        search_field.clear()
        search_field.send_keys(FULL_NAME)
    except TimeoutException:
        print("No search box found. Checking the Users list directly...")

    # Expected: Jane Smith appears with the Telemarketer role.
    short_wait = WebDriverWait(driver, 15)

    try:
        user_row = short_wait.until(
            EC.visibility_of_element_located(
                (
                    By.XPATH,
                    f"//*[self::tr or @role='row'][.//*[normalize-space()='{FULL_NAME}']]",
                )
            )
        )

        if USER_ROLE.lower() in user_row.text.lower():
            print("-----------------------------------")
            print("TEST TC-SORTR-17 PASSED")
            print(f"{FULL_NAME} appears with the {USER_ROLE} role.")
            print("-----------------------------------")
        else:
            print("-----------------------------------")
            print("TEST TC-SORTR-17 FAILED")
            print(f"{FULL_NAME} was found, but not with the {USER_ROLE} role.")
            print("Row text:", user_row.text)
            print("-----------------------------------")

    except TimeoutException:
        print("-----------------------------------")
        print("TEST TC-SORTR-17 FAILED")
        print(f"Step 4: {FULL_NAME} does not appear with the {USER_ROLE} role.")
        print("Current URL:", driver.current_url)
        print("-----------------------------------")

except TimeoutException:
    print("-----------------------------------")
    print("TEST TC-SORTR-17 FAILED")
    print("A required element did not appear in time.")
    print("Check the last progress message above.")
    print("Current URL:", driver.current_url)
    print("-----------------------------------")

except Exception as error:
    print("-----------------------------------")
    print("TEST TC-SORTR-17 FAILED")
    print("An unexpected error occurred:")
    print(error)
    print("-----------------------------------")

finally:
    input("\nPress Enter to close the browser...")
    driver.quit()