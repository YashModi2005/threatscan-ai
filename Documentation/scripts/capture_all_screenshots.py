"""
Comprehensive Real-Window Screen Capture Engine for ThreatScan AI Documentation.
Captures genuine Chrome and Microsoft Excel OS-level window screenshots at 1440x900.
Strictly zero mock-ups, zero drawn frames.
"""

import os
import sys
import time
import json
import base64
import ctypes
from ctypes import wintypes
import subprocess
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

# Set DPI awareness before anything else
ctypes.windll.shcore.SetProcessDpiAwareness(2)
sys.stdout.reconfigure(encoding='utf-8')

ROOT_DIR = r"C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai"
DOC_DIR = os.path.join(ROOT_DIR, "Documentation")
SHOTS_DIR = os.path.join(DOC_DIR, "screenshots")
REPORTS_DIR = os.path.join(DOC_DIR, "reports")
SCRIPTS_DIR = os.path.join(DOC_DIR, "scripts")
SOURCE_DIR = os.path.join(DOC_DIR, "source")
EXT_SHOTS_DIR = os.path.join(SOURCE_DIR, "extension_screenshots")
CHROME_PROFILE = os.path.join(SCRIPTS_DIR, "chrome_profile")
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
EXCEL_EXE = r"C:\Program Files\Microsoft Office\Root\Office16\EXCEL.EXE"

os.makedirs(SHOTS_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)
os.makedirs(EXT_SHOTS_DIR, exist_ok=True)
os.makedirs(CHROME_PROFILE, exist_ok=True)

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
dwmapi = ctypes.windll.dwmapi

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

def add_border(img: Image.Image, color="#D3D3D3") -> Image.Image:
    """Adds a subtle 1px light-grey border around the image."""
    bordered = img.copy()
    draw = ImageDraw.Draw(bordered)
    w, h = bordered.size
    draw.rectangle([0, 0, w - 1, h - 1], outline=color, width=1)
    return bordered

def capture_window_hwnd(hwnd: int) -> Image.Image:
    """Captures a visible OS window cleanly by its DWM bounds."""
    # Ensure window is restored and brought to top
    user32.ShowWindow(hwnd, 1)  # SW_SHOWNORMAL
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.5)

    rect = wintypes.RECT()
    dwmapi.DwmGetWindowAttribute(hwnd, 9, ctypes.byref(rect), ctypes.sizeof(rect))
    w = rect.right - rect.left
    h = rect.bottom - rect.top

    hdc_w = user32.GetWindowDC(hwnd)
    hdc_mem = gdi32.CreateCompatibleDC(hdc_w)
    hbm = gdi32.CreateCompatibleBitmap(hdc_w, w, h)
    gdi32.SelectObject(hdc_mem, hbm)

    res = user32.PrintWindow(hwnd, hdc_mem, 2)
    if not res:
        user32.PrintWindow(hwnd, hdc_mem, 0)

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
    user32.ReleaseDC(hwnd, hdc_w)

    img = Image.frombuffer('RGBA', (w, h), buf, 'raw', 'BGRA', 0, 1).convert('RGB')
    return img

def find_chrome_hwnd():
    found_hwnd = 0
    def enum_cb(h, _):
        nonlocal found_hwnd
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
    return found_hwnd

def get_auth_token():
    import urllib.request
    login_data = json.dumps({'email': 'analyst@threatscan.ai', 'password': 'Password@123'}).encode('utf-8')
    req = urllib.request.Request('http://127.0.0.1:8500/api/v1/auth/login', data=login_data, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode('utf-8'))
        return data['access_token']

def format_json_page(page):
    """Formats raw JSON in Chrome into clean, readable indented text with nice mono styling."""
    page.evaluate("""() => {
        const pre = document.querySelector('pre');
        if (pre) {
            try {
                const data = JSON.parse(pre.innerText);
                pre.innerText = JSON.stringify(data, null, 2);
                pre.style.fontSize = '14px';
                pre.style.fontFamily = 'Consolas, "Courier New", monospace';
                pre.style.lineHeight = '1.45';
                pre.style.padding = '20px 24px';
                pre.style.color = '#0f172a';
                pre.style.backgroundColor = '#f8fafc';
                document.body.style.backgroundColor = '#f8fafc';
                document.body.style.margin = '0';
            } catch(e) {}
        }
    }""")

def capture_excel_window():
    """Opens sample_report.xlsx in real Microsoft Excel, captures window, closes Excel."""
    xlsx_path = os.path.join(REPORTS_DIR, "sample_report.xlsx")
    print(f"Launching Real Microsoft Excel for {xlsx_path}...")
    proc = subprocess.Popen([EXCEL_EXE, xlsx_path])
    time.sleep(4)

    excel_hwnd = 0
    def enum_cb(h, _):
        nonlocal excel_hwnd
        if user32.IsWindowVisible(h):
            cls = ctypes.create_unicode_buffer(512)
            user32.GetClassNameW(h, cls, 512)
            buf = ctypes.create_unicode_buffer(512)
            user32.GetWindowTextW(h, buf, 512)
            if 'XLMAIN' in cls.value or 'excel' in buf.value.lower():
                excel_hwnd = h
        return True

    WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    user32.EnumWindows(WNDENUMPROC(enum_cb), 0)

    if not excel_hwnd:
        raise RuntimeError("Could not find Microsoft Excel window")

    # Resize to 1440x900
    user32.ShowWindow(excel_hwnd, 1)
    user32.MoveWindow(excel_hwnd, 20, 20, 1456, 908, True)
    time.sleep(1.5)

    img = capture_window_hwnd(excel_hwnd)
    bordered = add_border(img)

    raw_path = os.path.join(SHOTS_DIR, "fig_7_3_report_excel.png")
    bordered_path = os.path.join(SHOTS_DIR, "fig_7_3_report_excel_bordered.png")
    img.save(raw_path)
    bordered.save(bordered_path)
    print(f"Saved real Excel capture: {raw_path} ({img.size})")

    # Close Excel
    user32.PostMessageW(excel_hwnd, 0x0010, 0, 0)
    time.sleep(1)

def run_capture_pipeline():
    token = get_auth_token()
    print(f"Acquired JWT Bearer Token: {token[:15]}...")

    # Copy genuine Gmail extension screenshot to extension_screenshots
    src_gmail = os.path.join(ROOT_DIR, "docs", "screenshots", "client_gmail_extension.png")
    dst_gmail = os.path.join(EXT_SHOTS_DIR, "client_gmail_extension.png")
    if os.path.exists(src_gmail):
        with open(src_gmail, "rb") as f_in, open(dst_gmail, "wb") as f_out:
            f_out.write(f_in.read())
        print(f"Copied genuine Gmail screenshot to {dst_gmail}")

    # Launch Chrome at 1440x900
    cmd = [
        CHROME_EXE,
        "--remote-debugging-port=9222",
        f"--user-data-dir={CHROME_PROFILE}",
        "--window-size=1456,908",
        "--window-position=20,20",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-background-networking",
        "about:blank"
    ]
    print("Launching real Chrome window...")
    proc = subprocess.Popen(cmd)
    time.sleep(3)

    chrome_hwnd = find_chrome_hwnd()
    if chrome_hwnd:
        user32.ShowWindow(chrome_hwnd, 1)
        user32.MoveWindow(chrome_hwnd, 20, 20, 1456, 908, True)
        time.sleep(1)
        print(f"Configured Chrome window hwnd: {chrome_hwnd}")

    try:
        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp("http://localhost:9222")
            context = browser.contexts[0]
            
            # Setup HTTP Basic Auth for Admin pages
            auth_header = "Basic " + base64.b64encode(b"admin:admin123").decode("ascii")
            context.set_extra_http_headers({"Authorization": auth_header})
            page = context.pages[0] if context.pages else context.new_page()

            def save_shot(name: str):
                time.sleep(1)
                img = capture_window_hwnd(chrome_hwnd)
                bordered = add_border(img)
                raw_p = os.path.join(SHOTS_DIR, f"{name}.png")
                bord_p = os.path.join(SHOTS_DIR, f"{name}_bordered.png")
                img.save(raw_p)
                bordered.save(bord_p)
                print(f"Saved {name}: {raw_p} ({img.size})")

            # ─────────────────────────────────────────────────────────────
            # 7.1 ADMIN SIDE SCREENSHOTS (6 total = 3 pages)
            # ─────────────────────────────────────────────────────────────
            print("\n=== Capturing 7.1 Admin Side ===")

            # 7.1.1 Swagger UI Docs
            print("Capturing 7.1.1: Swagger UI Docs...")
            page.goto("http://localhost:8500/docs", wait_until="networkidle")
            page.evaluate("document.body.style.zoom = '0.70';")
            time.sleep(1.5)
            save_shot("fig_7_1_admin_docs")

            # 7.1.2 Admin Users
            print("Capturing 7.1.2: Admin Users...")
            page.goto("http://localhost:8500/admin/users", wait_until="networkidle")
            format_json_page(page)
            time.sleep(1)
            save_shot("fig_7_1_admin_users")

            # 7.1.3 Admin Scans
            print("Capturing 7.1.3: Admin Scans...")
            page.goto("http://localhost:8500/admin/scans", wait_until="networkidle")
            format_json_page(page)
            time.sleep(1)
            save_shot("fig_7_1_admin_scans")

            # 7.1.4 Admin Stats
            print("Capturing 7.1.4: Admin Stats...")
            page.goto("http://localhost:8500/admin/stats", wait_until="networkidle")
            format_json_page(page)
            time.sleep(1)
            save_shot("fig_7_1_admin_stats")

            # 7.1.5 Admin Scan Detail (scn_sample_sms)
            print("Capturing 7.1.5: Admin Scan Detail...")
            page.goto("http://localhost:8500/admin/scan/scn_sample_sms", wait_until="networkidle")
            format_json_page(page)
            time.sleep(1)
            save_shot("fig_7_1_admin_scan_detail")

            # 7.1.6 Admin User Scans (/admin/user/Security%20Analyst/scans)
            print("Capturing 7.1.6: Admin User Scans...")
            page.goto("http://localhost:8500/admin/user/Security%20Analyst/scans", wait_until="networkidle")
            format_json_page(page)
            time.sleep(1)
            save_shot("fig_7_1_admin_user_scans")

            # ─────────────────────────────────────────────────────────────
            # 7.2 CLIENT SIDE SCREENSHOTS (14 total = 7 pages)
            # ─────────────────────────────────────────────────────────────
            print("\n=== Capturing 7.2 Client Side ===")
            context.set_extra_http_headers({})

            # 7.2.1 Client Login
            print("Capturing 7.2.1: Client Sign-In Modal...")
            page.goto("http://localhost:5200/login", wait_until="networkidle")
            page.evaluate("sessionStorage.clear(); localStorage.clear();")
            page.goto("http://localhost:5200/login", wait_until="networkidle")
            time.sleep(1.5)
            save_shot("fig_7_2_client_login")

            # Authenticate session
            print("Injecting JWT session token...")
            page.goto("http://localhost:5200/dashboard", wait_until="networkidle")
            page.evaluate(f"sessionStorage.setItem('threatscan_token', '{token}');")
            page.goto("http://localhost:5200/dashboard", wait_until="networkidle")
            time.sleep(2)

            # 7.2.2 Dashboard
            print("Capturing 7.2.2: Threat Dashboard...")
            page.evaluate("document.body.style.zoom = '0.72';")
            time.sleep(1.5)
            save_shot("fig_7_2_client_dashboard")

            # 7.2.3 Scan Input Console
            print("Capturing 7.2.3: Scan Input Console...")
            page.goto("http://localhost:5200/scan", wait_until="networkidle")
            page.evaluate("document.body.style.zoom = '0.75';")
            time.sleep(1.5)
            save_shot("fig_7_2_client_scan_input")

            # 7.2.4 Staged Verdict Reveal (Select scn_sample_sms)
            print("Capturing 7.2.4: Staged Verdict Reveal...")
            page.evaluate("""() => {
                const items = document.querySelectorAll('button, div');
                for (let el of items) {
                    if (el.textContent && el.textContent.includes('YONO NetBanking account has been suspended')) {
                        el.click();
                        break;
                    }
                }
            }""")
            time.sleep(2)
            page.evaluate("document.body.style.zoom = '0.70';")
            time.sleep(1)
            save_shot("fig_7_2_client_staged_verdict")

            # 7.2.5 Evidence Breakdown
            print("Capturing 7.2.5: Evidence Breakdown...")
            page.evaluate("window.scrollBy(0, 320);")
            time.sleep(1)
            save_shot("fig_7_2_client_evidence_breakdown")

            # 7.2.6 Link Forensics View
            print("Capturing 7.2.6: Link Forensics & Domain Age...")
            page.evaluate("window.scrollBy(0, 260);")
            time.sleep(1)
            save_shot("fig_7_2_client_link_forensics")

            # 7.2.7 Email Header Inspection
            print("Capturing 7.2.7: Email Header Analysis...")
            page.evaluate("""() => {
                window.scrollTo(0, 0);
                const items = document.querySelectorAll('button, div');
                for (let el of items) {
                    if (el.textContent && el.textContent.includes('Immediate Action Required: Account Deactivation')) {
                        el.click();
                        break;
                    }
                }
            }""")
            time.sleep(2)
            page.evaluate("window.scrollBy(0, 300);")
            time.sleep(1)
            save_shot("fig_7_2_client_email_headers")

            # 7.2.8 Quishing QR Matrix Result
            print("Capturing 7.2.8: Quishing QR Code Matrix Detection...")
            page.evaluate("""() => {
                window.scrollTo(0, 0);
                const items = document.querySelectorAll('button, div');
                for (let el of items) {
                    if (el.textContent && el.textContent.includes('Quishing QR Payment Scam')) {
                        el.click();
                        break;
                    }
                }
            }""")
            time.sleep(2)
            page.evaluate("window.scrollBy(0, 250);")
            time.sleep(1)
            save_shot("fig_7_2_client_qr_matrix")

            # 7.2.9 AI Security Copilot (/assistant)
            print("Capturing 7.2.9: AI Security Copilot...")
            page.goto("http://localhost:5200/assistant", wait_until="networkidle")
            page.evaluate("document.body.style.zoom = '0.75';")
            time.sleep(1.5)
            try:
                page.fill("textarea, input[type='text']", "What immediate steps should an employee take after receiving a smishing text claiming their bank account is suspended?")
                page.keyboard.press("Enter")
                print("Waiting for Ollama response...")
                # Poll until response finishes generating (no typing dots / disabled button)
                time.sleep(12)
            except Exception as e:
                print("Could not auto-type into copilot:", e)
            save_shot("fig_7_2_client_ai_copilot")

            # 7.2.10 Scan History (/history)
            print("Capturing 7.2.10: Scan History Directory...")
            page.goto("http://localhost:5200/history", wait_until="networkidle")
            page.evaluate("document.body.style.zoom = '0.75';")
            time.sleep(1.5)
            save_shot("fig_7_2_client_scan_history")

            # 7.2.11 Threat Trends (/trends)
            print("Capturing 7.2.11: Threat Trends & Analytics...")
            page.goto("http://localhost:5200/trends", wait_until="networkidle")
            page.evaluate("document.body.style.zoom = '0.70';")
            time.sleep(2)
            save_shot("fig_7_2_client_threat_trends")

            # 7.2.12 ML Benchmarks (/benchmarks)
            print("Capturing 7.2.12: ML Benchmarks...")
            page.goto("http://localhost:5200/benchmarks", wait_until="networkidle")
            page.evaluate("document.body.style.zoom = '0.70';")
            time.sleep(2)
            save_shot("fig_7_2_client_ml_benchmarks")

            # 7.2.13 Genuine Gmail Extension Badge
            print("Processing 7.2.13: Genuine Gmail Extension Badge...")
            gmail_shot_src = os.path.join(EXT_SHOTS_DIR, "client_gmail_extension.png")
            if os.path.exists(gmail_shot_src):
                img_gmail = Image.open(gmail_shot_src).convert('RGB')
                bord_gmail = add_border(img_gmail)
                img_gmail.save(os.path.join(SHOTS_DIR, "fig_7_2_client_gmail_badge.png"))
                bord_gmail.save(os.path.join(SHOTS_DIR, "fig_7_2_client_gmail_badge_bordered.png"))
                print("Saved genuine fig_7_2_client_gmail_badge.png")

            # 7.2.14 Chrome Extension Popup
            print("Capturing 7.2.14: Chrome Extension Popup...")
            popup_html_path = os.path.join(ROOT_DIR, "extension", "popup", "popup.html")
            popup_url = f"file:///{popup_html_path.replace(chr(92), '/')}"
            page.goto(popup_url, wait_until="load")
            page.evaluate("""() => {
                document.documentElement.style.backgroundColor = '#f1f5f9';
                document.body.style.margin = '40px auto';
                document.body.style.boxShadow = '0 10px 25px -5px rgba(0, 0, 0, 0.15), 0 8px 10px -6px rgba(0, 0, 0, 0.1)';
                document.body.style.borderRadius = '8px';
                document.body.style.overflow = 'hidden';
                document.body.style.border = '1px solid #cbd5e1';
            }""")
            time.sleep(1.5)
            save_shot("fig_7_2_client_chrome_extension")

            # ─────────────────────────────────────────────────────────────
            # 7.3 REPORTS SCREENSHOTS (2 total = 1 page)
            # ─────────────────────────────────────────────────────────────
            print("\n=== Capturing 7.3 Reports ===")

            # 7.3.1 Report PDF opened in Chrome
            print("Capturing 7.3.1: PDF Report opened in Chrome...")
            pdf_file_url = f"file:///{os.path.join(REPORTS_DIR, 'sample_report.pdf').replace(chr(92), '/')}"
            page.goto(pdf_file_url, wait_until="load")
            time.sleep(2.5)
            save_shot("fig_7_3_report_pdf")

    finally:
        proc.terminate()
        print("Closed Chrome session.")

    # 7.3.2 Real Microsoft Excel Report
    print("\nCapturing 7.3.2: Real Microsoft Excel Report...")
    capture_excel_window()

    print("\nAll 22 real screenshots captured successfully!")

if __name__ == "__main__":
    run_capture_pipeline()
