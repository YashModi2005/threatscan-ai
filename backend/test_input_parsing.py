"""Parsers must stay linear on hostile input (scans accept up to 100 KB) and keep extracting correctly.

Run: python test_input_parsing.py   or   pytest test_input_parsing.py
"""
import time

from app.services.url_engine import URLEngineService
from app.services.email_parser import EmailParserService

N = 100_000  # MAX_SCAN_TEXT_CHARS
HOSTILE = {
    "unclosed anchors": '<a href="x">' * (N // 12),
    "anchors without >": "<a " * (N // 3),
    "unterminated href": '<a href="' * (N // 9),
    "long url": "http://" + "a" * (N - 7),
    "dotted header": "From: " + "a." * (N // 2),
    "header without @": "From: " + "a" * N,
}


def test_extraction_is_correct():
    html = '<p><a class="x" href="https://evil.xyz/login?a=1&amp;b=2">https://<b>paypal.com</b></a> and http://plain.top/x.</p>'
    links = URLEngineService.extract_urls(html)
    assert links[0] == {"url": "https://evil.xyz/login?a=1&b=2", "display": "https://paypal.com"}
    assert any(link["url"] == "http://plain.top/x" for link in links)
    assert URLEngineService.extract_urls("<A HREF='http://a.tk'>click</A>")[0]["url"] == "http://a.tk"
    assert URLEngineService.extract_urls("no links here") == []

    raw = 'From: "service@paypal.com" <alerts@paypa1-secure.xyz>\nReply-To: collect@gmail.com\n\nbody'
    issues = [m["issue"] for m in EmailParserService.parse_raw_email(raw)["mismatches"]]
    # The angle-bracket address is the sender; the display-name address is the spoof
    assert any("service@paypal.com" in i and "alerts@paypa1-secure.xyz" in i for i in issues), issues
    assert any("collect@gmail.com" in i for i in issues), issues


def test_parsers_stay_fast_on_hostile_input():
    for name, text in HOSTILE.items():
        for fn in (URLEngineService.extract_urls, EmailParserService.parse_raw_email):
            start = time.perf_counter()
            fn(text)
            elapsed = time.perf_counter() - start
            assert elapsed < 2, f"{fn.__qualname__} took {elapsed:.1f}s on {name!r}"


if __name__ == "__main__":
    test_extraction_is_correct()
    test_parsers_stay_fast_on_hostile_input()
    print("PASS: input parsing correctness and hostile-input timing")
