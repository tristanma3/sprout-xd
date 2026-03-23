"""
Sprout Review Bot — Combined

Priority order each step:
  1. "Finish Review"  → click it
  2. "Submit"         → click it (waits for next screen)
  3. ">"              → advance to next application

Stops at 46 of 46.

SETUP:
    pip install selenium

Launch Chrome with:
    & "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\chrome-debug"

Then run:
    python sprout_bot.py
"""

import time, sys, subprocess

try:
    from selenium import webdriver
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "selenium"])
    from selenium import webdriver

from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException

LOOP_DELAY   = 2.0
AFTER_SUBMIT = 3.0
MAX_ITER     = 500


def get_driver():
    options = webdriver.ChromeOptions()
    options.debugger_address = "localhost:9222"
    return webdriver.Chrome(options=options)


def find_button_by_text(driver, text):
    try:
        btn = driver.find_element(By.XPATH, f"//button[normalize-space(text())='{text}']")
        if btn.is_displayed() and btn.is_enabled():
            return btn
    except NoSuchElementException:
        pass
    return None


def find_next_button(driver):
    try:
        btn = driver.find_element(By.XPATH, "//button[.//*[contains(@class,'lucide-chevron-right')]]")
        if btn.is_displayed() and btn.is_enabled():
            return btn
    except NoSuchElementException:
        pass
    return None


def get_counter(driver):
    try:
        el = driver.find_element(By.XPATH, "//*[contains(text(),' of 46')]")
        parts = el.text.strip().split(" of ")
        return int(parts[0].strip()), int(parts[1].strip())
    except (NoSuchElementException, ValueError, IndexError):
        return None, None


def main():
    print("Connecting to Chrome on port 9222...")
    try:
        driver = get_driver()
    except Exception as e:
        print(f"\n❌ Could not connect: {e}")
        print('Make sure Chrome is running with --remote-debugging-port=9222')
        sys.exit(1)

    print(f"✅ Connected! {driver.current_url}\n")
    input("Navigate to your Sprout Review page, then press Enter to start... ")
    print("\nBot running! Press Ctrl+C to stop.\n")

    for step in range(1, MAX_ITER + 1):
        print(f"── Step {step} ──")

        current, total = get_counter(driver)
        if current is not None:
            print(f"  Counter: {current} of {total}")
            if current >= total:
                print("✅ Reached the end!")
                break
        else:
            print("  Counter: not readable yet")

        try:
            # 1. Finish Review
            btn = find_button_by_text(driver, "Finish Review")
            if btn:
                print("  ✅ Clicking 'Finish Review'")
                driver.execute_script("arguments[0].click();", btn)
                time.sleep(LOOP_DELAY)
                continue

            # 2. Submit
            btn = find_button_by_text(driver, "Submit")
            if btn:
                print("  ✅ Clicking 'Submit'")
                driver.execute_script("arguments[0].click();", btn)
                print(f"  ⏳ Waiting {AFTER_SUBMIT}s for next screen...")
                time.sleep(AFTER_SUBMIT)
                continue

            # 3. Next (>)
            nxt = find_next_button(driver)
            if nxt:
                print("  ➡️  Clicking '>'")
                driver.execute_script("arguments[0].click();", nxt)
                time.sleep(LOOP_DELAY + 0.5)
            else:
                print("  ⚠️  No button found — waiting...")
                time.sleep(2)

        except StaleElementReferenceException:
            time.sleep(0.5)

    else:
        print(f"\n⚠️  Stopped after {MAX_ITER} steps.")

    print("\nBot finished.")


if __name__ == "__main__":
    main()