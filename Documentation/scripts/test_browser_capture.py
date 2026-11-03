"""
Test real Chrome browser launch and OS-level window capture using mss and Playwright CDP.
"""

import os
import time
import subprocess
import mss
from PIL import Image
from playwright.sync_api import sync_playwright

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFILE_DIR = r"C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai\Documentation\scripts\chrome_profile"
os.makedirs(PROFILE_DIR, exist_ok=True)

# Launch Chrome with remote debugging
cmd = [
    CHROME_PATH,
    "--remote-debugging-port=9222",
    f"--user-data-dir={PROFILE_DIR}",
    "--window-size=1920,1080",
    "--window-position=0,0",
    "--no-first-run",
    "--no-default-browser-check",
    "http://localhost:8500/docs"
]

print("Launching Chrome...")
proc = subprocess.Popen(cmd)
time.sleep(3)

try:
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp("http://localhost:9222")
        context = browser.contexts[0]
        page = context.pages[0]
        page.wait_for_load_state("networkidle")
        print("Page title:", page.title())
        
        # Take OS level capture
        time.sleep(1)
        with mss.mss() as sct:
            # capture primary monitor
            mon = sct.monitors[1]
            print("Primary monitor:", mon)
            shot = sct.grab(mon)
            img = Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")
            test_path = r"C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai\Documentation\screenshots\test_capture.png"
            os.makedirs(os.path.dirname(test_path), exist_ok=True)
            img.save(test_path)
            print(f"Saved {test_path} ({img.size})")

finally:
    proc.terminate()
    print("Closed Chrome")
