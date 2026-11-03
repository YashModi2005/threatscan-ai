import os
import sys
import json
import urllib.request
from playwright.sync_api import sync_playwright

login_data = json.dumps({'email': 'analyst@threatscan.ai', 'password': 'Password@123'}).encode()
req = urllib.request.Request('http://127.0.0.1:8500/api/v1/auth/login', data=login_data, headers={'Content-Type': 'application/json'})
token = json.loads(urllib.request.urlopen(req).read().decode())['access_token']

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto('http://localhost:5200/dashboard')
    page.evaluate(f'sessionStorage.setItem("threatscan_token", "{token}");')
    
    # Trends
    page.goto('http://localhost:5200/trends')
    page.wait_for_timeout(2000)
    print("Trends text:\n", page.inner_text('body')[:300])
    
    # Benchmarks
    page.goto('http://localhost:5200/benchmarks')
    page.wait_for_timeout(2000)
    print("\nBenchmarks text:\n", page.inner_text('body')[:300])

    # History
    page.goto('http://localhost:5200/history')
    page.wait_for_timeout(2000)
    print("\nHistory text:\n", page.inner_text('body')[:300])
