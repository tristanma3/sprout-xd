"""
Sprout Review Bot — attaches to YOUR existing Chrome (already logged in)

SETUP (one-time):
    pip install selenium

STEP 1 — Close Chrome completely, then relaunch it with the debug flag.
  Run this in PowerShell:

    & "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\chrome-debug"

  Log in to app.usesprout.com and go to your Review page.

STEP 2 — Run this script:
    python sprout_bot.py
"""

import time
import sys
import subprocess

try:
    from selenium import webdriver
except ImportError:
    print("Installing selenium...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "selenium"])
    from selenium import webdriver

from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException

LOOP_DELAY = 1.5
MAX_ITER   = 500


def get_driver():
    options = webdriver.ChromeOptions()
    options.debugger_address = "localhost:9222"
    return webdriver.Chrome(options=options)


def find_skip_button(driver):
    try:
        btn = driver.find_element(By.XPATH, "//button[normalize-space(text())='Skip this question']")
        if btn.is_displayed() and btn.is_enabled():
            return btn
    except NoSuchElementException:
        pass
    return None


def find_next_button(driver):
    """
    From the inspected HTML, the > button contains an SVG with:
      class="lucide lucide-chevron-right ..."
    We find the button that wraps that SVG.
    """
    try:
        btn = driver.find_element(
            By.XPATH,
            "//button[.//*[contains(@class,'lucide-chevron-right')]]"
        )
        if btn.is_displayed() and btn.is_enabled():
            return btn
    except NoSuchElementException:
        pass
    return None


def get_counter(driver):
    """Return (current, total) from the 'N of 46' counter, or (None, None)."""
    try:
        el = driver.find_element(By.XPATH, "//*[contains(text(),' of 46')]")
        parts = el.text.strip().split(" of ")
        return int(parts[0].strip()), int(parts[1].strip())
    except (NoSuchElementException, ValueError, IndexError):
        return None, None


def main():
    print("Connecting to your Chrome session...")
    try:
        driver = get_driver()
    except Exception as e:
        print(f"\n❌ Could not connect: {e}")
        print("\nMake sure you launched Chrome with:")
        print('  & "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\\chrome-debug"')
        sys.exit(1)

    print(f"✅ Connected! Current page: {driver.current_url}\n")
    input("Navigate to your Sprout Review page, then press Enter to start... ")
    print("\nBot running! Press Ctrl+C to stop.\n")

    for step in range(1, MAX_ITER + 1):
        print(f"── Step {step} ──")

        current, total = get_counter(driver)
        if current is not None:
            print(f"  Counter: {current} of {total}")
            if current >= total:
                print("✅ Done — reached the end!")
                break
        else:
            print("  Counter: not readable yet")

        try:
            btn = find_skip_button(driver)
            if btn:
                print("  ✅ Clicking 'Skip this question'")
                driver.execute_script("arguments[0].click();", btn)
                time.sleep(LOOP_DELAY)
                continue

            nxt = find_next_button(driver)
            if nxt:
                print("  ➡️  Clicking '>'")
                driver.execute_script("arguments[0].click();", nxt)
                time.sleep(LOOP_DELAY + 0.5)
            else:
                print("  ⚠️  Could not find '>' button — waiting...")
                time.sleep(2)

        except StaleElementReferenceException:
            time.sleep(0.5)

    else:
        print(f"\n⚠️  Stopped after {MAX_ITER} steps.")

    print("\nBot finished.")


if __name__ == "__main__":
    main()