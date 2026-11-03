import os
import sys
import time
import json
import urllib.request
import ctypes
from ctypes import wintypes
import subprocess
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw

ctypes.windll.shcore.SetProcessDpiAwareness(2)
sys.stdout.reconfigure(encoding='utf-8')

ROOT_DIR = r"C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai"
DOC_DIR = os.path.join(ROOT_DIR, "Documentation")
SHOTS_DIR = os.path.join(DOC_DIR, "screenshots")
SCRIPTS_DIR = os.path.join(DOC_DIR, "scripts")
CHROME_PROFILE = os.path.join(SCRIPTS_DIR, "chrome_profile")
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
dwmapi = ctypes.windll.dwmapi

# Launch Chrome
proc = subprocess.Popen([
    CHROME_EXE,
    "--remote-debugging-port=9222",
    f"--user-data-dir={CHROME_PROFILE}",
    "--window-size=1456,908",
    "--window-position=20,20",
    "--no-first-run",
    "--no-default-browser-check",
    "about:blank"
])
time.sleep(3)

found_hwnd = 0
def enum_cb(h, _):
    global found_hwnd
    if user32.IsWindowVisible(h):
        cls = ctypes.create_unicode_buffer(512)
        user32.GetClassNameW(h, cls, 512)
        buf = ctypes.create_unicode_buffer(512)
        user32.GetWindowTextW(h, buf, 512)
        if 'Chrome_WidgetWin_1' in cls.value and buf.value:
            found_hwnd = h
    return True

WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
user32.EnumWindows(WNDENUMPROC(enum_cb), 0)

user32.ShowWindow(found_hwnd, 1)
user32.MoveWindow(found_hwnd, 20, 20, 1456, 908, True)
time.sleep(1)

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://localhost:9222")
    context = browser.contexts[0]
    page = context.pages[0] if context.pages else context.new_page()

    login_data = json.dumps({'email': 'analyst@threatscan.ai', 'password': 'Password@123'}).encode()
    req = urllib.request.Request('http://127.0.0.1:8500/api/v1/auth/login', data=login_data, headers={'Content-Type': 'application/json'})
    token = json.loads(urllib.request.urlopen(req).read().decode())['access_token']

    # Go to app, set token
    page.goto("http://localhost:5200/dashboard", wait_until="networkidle")
    page.evaluate(f"sessionStorage.setItem('threatscan_token', '{token}');")
    page.goto("http://localhost:5200/assistant", wait_until="networkidle")
    page.evaluate("document.body.style.zoom = '0.75';")
    time.sleep(2)

    # If login modal appeared, close or submit
    if page.locator("button:has-text('Sign In with Password')").count() > 0:
        page.locator("input[placeholder*='email'], input[type='email']").first.fill("analyst@threatscan.ai")
        page.locator("input[type='password']").first.fill("Password@123")
        page.click("button:has-text('Sign In with Password')")
        time.sleep(2)

    # Click the chip "Accidental OTP Disclosure"
    print("Clicking suggested chip...")
    chip = page.locator("button:has-text('Accidental OTP Disclosure')").first
    chip.click()
    print("Clicked chip! Waiting for Ollama response to complete...")

    # Wait for reasoning to appear and then disappear
    time.sleep(3)
    for i in range(40):
        time.sleep(1.5)
        content = page.content()
        if "reasoning..." not in content.lower() and i > 4:
            print(f"Ollama streaming completed after ~{(i+1)*1.5:.1f}s!")
            break

    time.sleep(2)

    # Capture window
    rect = wintypes.RECT()
    dwmapi.DwmGetWindowAttribute(found_hwnd, 9, ctypes.byref(rect), ctypes.sizeof(rect))
    w = rect.right - rect.left
    h = rect.bottom - rect.top

    hdc_w = user32.GetWindowDC(found_hwnd)
    hdc_mem = gdi32.CreateCompatibleDC(hdc_w)
    hbm = gdi32.CreateCompatibleBitmap(hdc_w, w, h)
    gdi32.SelectObject(hdc_mem, hbm)
    user32.PrintWindow(found_hwnd, hdc_mem, 2)

    class BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [
            ('biSize', wintypes.DWORD),
            ('biWidth', wintypes.LONG),
            ('biHeight', wintypes.LONG),
            ('biPlanes', wintypes.WORD),
            ('biBitCount', wintypes.WORD),
            ('biCompression', wintypes.DWORD),
            ('biSizeImage', wintypes.DWORD),
            ('biXPelsPerMeter', wintypes.LONG),
            ('biYPelsPerMeter', wintypes.LONG),
            ('biClrUsed', wintypes.DWORD),
            ('biClrImportant', wintypes.DWORD)
        ]

    bmi = BITMAPINFOHEADER()
    bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bmi.biWidth = w
    bmi.biHeight = -h
    bmi.biPlanes = 1
    bmi.biBitCount = 32
    bmi.biCompression = 0

    buf = (ctypes.c_char * (w * h * 4))()
    gdi32.GetDIBits(hdc_mem, hbm, 0, h, buf, ctypes.byref(bmi), 0)
    gdi32.DeleteObject(hbm)
    gdi32.DeleteDC(hdc_mem)
    user32.ReleaseDC(found_hwnd, hdc_w)

    img = Image.frombuffer('RGBA', (w, h), buf, 'raw', 'BGRA', 0, 1).convert('RGB')
    bordered = img.copy()
    draw = ImageDraw.Draw(bordered)
    draw.rectangle([0, 0, w - 1, h - 1], outline="#D3D3D3", width=1)

    raw_p = os.path.join(SHOTS_DIR, "fig_7_2_client_ai_copilot.png")
    bord_p = os.path.join(SHOTS_DIR, "fig_7_2_client_ai_copilot_bordered.png")
    img.save(raw_p)
    bordered.save(bord_p)
    print(f"Saved completed copilot: {raw_p} ({img.size})")

proc.terminate()
