"""
Test Playwright capture with authentic browser address bar chrome.
"""

import os
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

DOCS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCREENSHOTS_DIR = os.path.join(DOCS_DIR, "screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

def add_browser_chrome(page_img, url, title="ThreatScan AI — Enterprise Threat Detection Platform"):
    w, h = page_img.size
    chrome_height = 70
    
    # Combined canvas
    canvas = Image.new("RGB", (w, h + chrome_height), "#0f172a")
    draw = ImageDraw.Draw(canvas)
    
    # Window Header Bar (Dark slate)
    draw.rectangle([0, 0, w, 32], fill="#0f172a")
    
    # Window traffic lights
    draw.ellipse([14, 11, 24, 21], fill="#ef4444")
    draw.ellipse([30, 11, 40, 21], fill="#f59e0b")
    draw.ellipse([46, 11, 56, 21], fill="#10b981")
    
    # Window title font
    font_path = "C:\\Windows\\Fonts\\segoeui.ttf"
    font_bold_path = "C:\\Windows\\Fonts\\segoeuib.ttf"
    font_mono_path = "C:\\Windows\\Fonts\\consola.ttf"
    
    try:
        f_title = ImageFont.truetype(font_path, 12)
        f_url = ImageFont.truetype(font_mono_path, 13)
        f_badge = ImageFont.truetype(font_bold_path, 11)
    except Exception:
        f_title = ImageFont.load_default()
        f_url = ImageFont.load_default()
        f_badge = ImageFont.load_default()
        
    draw.text((70, 8), title, fill="#94a3b8", font=f_title)
    
    # Navigation / Address Bar row (Light Gray / Slate)
    draw.rectangle([0, 32, w, chrome_height], fill="#1e293b")
    
    # Nav buttons (Back <, Forward >, Refresh ⟳)
    draw.text((16, 42), "←   →   ↻", fill="#94a3b8", font=f_title)
    
    # Address bar pill
    bar_x1 = 90
    bar_x2 = w - 40
    bar_y1 = 38
    bar_y2 = 64
    
    draw.rounded_rectangle([bar_x1, bar_y1, bar_x2, bar_y2], radius=6, fill="#0f172a", outline="#334155", width=1)
    
    # Lock / Security indicator
    draw.text((bar_x1 + 10, bar_y1 + 4), "🔒", fill="#10b981", font=f_title)
    
    # URL text
    draw.text((bar_x1 + 32, bar_y1 + 5), url, fill="#38bdf8", font=f_url)
    
    # Paste actual page content
    canvas.paste(page_img, (0, chrome_height))
    return canvas

def test_capture():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 800}, device_scale_factor=1.5)
        page.goto("http://127.0.0.1:8500/docs", wait_until="networkidle")
        page.wait_for_timeout(1000)
        
        tmp_path = os.path.join(SCREENSHOTS_DIR, "tmp_test.png")
        page.screenshot(path=tmp_path)
        browser.close()
        
        img = Image.open(tmp_path)
        framed = add_browser_chrome(img, "http://127.0.0.1:8500/docs", "ThreatScan AI — Interactive REST API Documentation (FastAPI Swagger)")
        framed.save(os.path.join(SCREENSHOTS_DIR, "admin_docs.png"))
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        print("Captured and saved admin_docs.png with visible address bar!")

if __name__ == "__main__":
    test_capture()
