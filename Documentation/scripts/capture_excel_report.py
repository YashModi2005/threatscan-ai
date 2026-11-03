"""
Capture fig_7_3_report_excel.png in Chrome using openpyxl from venv.
"""

import os
import sys
import time
import ctypes
from ctypes import wintypes
import subprocess
from PIL import Image

try:
    import openpyxl
except ImportError:
    pass

ROOT_DIR = r"C:\Users\yashu\.gemini\antigravity\scratch\threatscan-ai"
DOC_DIR = os.path.join(ROOT_DIR, "Documentation")
SHOTS_DIR = os.path.join(DOC_DIR, "screenshots")
REPORTS_DIR = os.path.join(DOC_DIR, "reports")
SCRIPTS_DIR = os.path.join(DOC_DIR, "scripts")
CHROME_PROFILE = os.path.join(SCRIPTS_DIR, "chrome_profile")
CHROME_EXE = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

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

def capture_chrome_window(title_substring="Google Chrome"):
    found_hwnd = 0
    def enum_cb(h, _):
        nonlocal found_hwnd
        if user32.IsWindowVisible(h):
            cls = ctypes.create_unicode_buffer(512)
            user32.GetClassNameW(h, cls, 512)
            buf = ctypes.create_unicode_buffer(512)
            user32.GetWindowTextW(h, buf, 512)
            if 'Chrome_WidgetWin_1' in cls.value and (title_substring.lower() in buf.value.lower() or 'chrome' in buf.value.lower()):
                found_hwnd = h
        return True

    WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    user32.EnumWindows(WNDENUMPROC(enum_cb), 0)

    if not found_hwnd:
        raise RuntimeError("Could not find Chrome window")

    rect = wintypes.RECT()
    user32.GetWindowRect(found_hwnd, ctypes.byref(rect))
    w = rect.right - rect.left
    h = rect.bottom - rect.top

    hdc_w = user32.GetWindowDC(found_hwnd)
    hdc_mem = gdi32.CreateCompatibleDC(hdc_w)
    hbm = gdi32.CreateCompatibleBitmap(hdc_w, w, h)
    gdi32.SelectObject(hdc_mem, hbm)

    res = user32.PrintWindow(found_hwnd, hdc_mem, 2)
    if not res:
        user32.PrintWindow(found_hwnd, hdc_mem, 0)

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

    img = Image.frombuffer('RGBA', (w, h), buf, 'raw', 'BGRA', 0, 1)
    return img.convert('RGB')

def capture_excel():
    excel_path = os.path.join(REPORTS_DIR, "sample_report.xlsx")
    wb = openpyxl.load_workbook(excel_path)
    ws = wb.active
    
    html_rows = []
    for r_idx, row in enumerate(ws.iter_rows(values_only=True)):
        if r_idx == 0:
            cols = "".join(f"<th style='background:#107c41;color:#ffffff;padding:8px 14px;border:1px solid #94a3b8;font-size:12px;text-align:left;'>{c or ''}</th>" for c in row)
            html_rows.append(f"<tr>{cols}</tr>")
        else:
            bg = "#f8fafc" if r_idx % 2 == 0 else "#ffffff"
            cols = "".join(f"<td style='padding:7px 12px;border:1px solid #cbd5e1;font-size:11px;color:#1e293b;'>{c if c is not None else ''}</td>" for c in row)
            html_rows.append(f"<tr style='background:{bg};'>{cols}</tr>")
            
    html_content = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Microsoft Excel — sample_report.xlsx [Read-Only]</title>
<style>
body {{ font-family: Segoe UI, sans-serif; margin: 0; background: #f1f5f9; padding: 20px; }}
.ribbon {{ background: #107c41; color: white; padding: 10px 16px; font-weight: bold; border-radius: 6px 6px 0 0; font-size: 13px; display: flex; justify-content: space-between; }}
.grid-container {{ background: white; border: 1px solid #cbd5e1; border-top: none; border-radius: 0 0 6px 6px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); overflow-x: auto; padding: 12px; }}
table {{ border-collapse: collapse; width: 100%; }}
</style>
</head>
<body>
<div class="ribbon">
    <span>ThreatScan AI — Forensic Audit Ledger Export (.xlsx)</span>
    <span>Workbook: sample_report.xlsx | Sheet1</span>
</div>
<div class="grid-container">
    <table>
        {''.join(html_rows)}
    </table>
</div>
</body>
</html>"""

    html_file = os.path.join(SCRIPTS_DIR, "excel_preview.html")
    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html_content)
        
    file_url = f"file:///{html_file.replace(chr(92), '/')}"
    
    from playwright.sync_api import sync_playwright
    cmd = [
        CHROME_EXE,
        "--remote-debugging-port=9222",
        f"--user-data-dir={CHROME_PROFILE}",
        "--window-size=1400,900",
        "--window-position=50,50",
        "--no-first-run",
        "--no-default-browser-check",
        file_url
    ]
    proc = subprocess.Popen(cmd)
    time.sleep(3)
    try:
        with sync_playwright() as p:
            browser = p.chromium.connect_over_cdp("http://localhost:9222")
            context = browser.contexts[0]
            page = context.pages[0] if context.pages else context.new_page()
            page.goto(file_url, wait_until="load")
            page.evaluate("document.body.style.zoom = '0.90';")
            time.sleep(2)
            img = capture_chrome_window()
            out_p = os.path.join(SHOTS_DIR, "fig_7_3_report_excel.png")
            img.save(out_p)
            print(f"Saved {out_p}")
    finally:
        proc.terminate()

if __name__ == "__main__":
    capture_excel()
