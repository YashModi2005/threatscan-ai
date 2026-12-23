import datetime
import re
import time
import urllib.parse
from functools import lru_cache
from html.parser import HTMLParser
import httpx
from typing import List, Dict, Any, Optional

from app.services.url_features import (
    KNOWN_SHORTENERS, SUSPICIOUS_TLDS, impersonated_brand, is_official, lure_words, parse_url, shannon_entropy
)

DYNAMIC_QR_SERVICES = {
    "qr-codes.io", "qrco.de", "me-qr.com", "qr-code-generator.com",
    "qrfy.com", "flowcode.com", "beaconstac.com", "unicheck.qr",
    "qr.link", "scanova.io", "kaywa.com"
}

# Local in-memory cache for RDAP/WHOIS domain lookup results
RDAP_CACHE: Dict[str, Dict[str, Any]] = {}


@lru_cache(maxsize=1)
def _ssl_context():
    return httpx.create_ssl_context()  # slow to build (about 0.2 s), so build it once


class _AnchorCollector(HTMLParser):
    """Collects <a href> targets with their visible text in one linear pass.

    Replaces a regex that went quadratic on unclosed anchors (minutes of CPU for one 100 KB scan).
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links: List[Dict[str, str]] = []
        self._href: Optional[str] = None
        self._text: List[str] = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            self._href = href.strip() if href and href.strip() else None
            self._text = []

    def handle_data(self, data):
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag):
        if tag == "a":
            if self._href:
                self.links.append({"url": self._href, "display": "".join(self._text).strip()})
            self._href = None


class URLEngineService:
    @staticmethod
    def extract_urls(text: str) -> List[Dict[str, str]]:
        """
        Extracts URLs and potential anchor tag display text mismatches.
        """
        extracted = []

        # 1. HTML anchors: <a href="target">display text</a>
        if re.search(r'<a\s', text, re.IGNORECASE):
            collector = _AnchorCollector()
            collector.feed(text)
            collector.close()
            extracted.extend(collector.links)

        # 2. Extract standard plaintext HTTP/HTTPS URLs
        raw_urls = re.findall(r'https?://[^\s<>"\',;]+', text, re.IGNORECASE)
        existing_targets = {item["url"] for item in extracted}
        
        for url in raw_urls:
            cleaned_url = url.rstrip('.,;)!">')
            if cleaned_url not in existing_targets:
                extracted.append({"url": cleaned_url, "display": None})
                existing_targets.add(cleaned_url)

        # 3. Extract UPI payment URLs (upi://pay?...)
        raw_upi = re.findall(r'upi://[^\s<>"\',;]+', text, re.IGNORECASE)
        for u in raw_upi:
            cleaned_u = u.rstrip('.,;)!">')
            if cleaned_u not in existing_targets:
                extracted.append({"url": cleaned_u, "display": None})
                existing_targets.add(cleaned_u)

        return extracted

    @classmethod
    async def query_rdap_domain_age(cls, domain: str) -> Optional[int]:
        """
        Real age of a registered domain in days, from the public RDAP service.
        Returns None when the age is not known. It is never estimated: a made-up age is worse than none.
        """
        cached = RDAP_CACHE.get(domain)
        if cached and time.time() < cached["expires"]:
            return cached["age_days"]

        age_days = None
        try:
            async with httpx.AsyncClient(timeout=4.0, follow_redirects=True, verify=_ssl_context()) as client:
                res = await client.get(f"https://rdap.org/domain/{urllib.parse.quote(domain)}")
            if res.status_code == 200:
                for event in res.json().get("events", []):
                    if event.get("eventAction") == "registration" and event.get("eventDate"):
                        registered = datetime.datetime.fromisoformat(event["eventDate"].replace("Z", "+00:00"))
                        if registered.tzinfo is None:
                            registered = registered.replace(tzinfo=datetime.timezone.utc)
                        age_days = max(0, (datetime.datetime.now(datetime.timezone.utc) - registered).days)
                        break
        except (httpx.HTTPError, ValueError, AttributeError, TypeError) as e:
            print(f"Domain age lookup failed for {domain}: {type(e).__name__}")

        if len(RDAP_CACHE) >= 10_000:
            # shortcut: drops the whole cache instead of evicting oldest entries; fine at this size, use an LRU if lookups get hot
            RDAP_CACHE.clear()
        # A failed lookup is retried after 10 minutes, a real answer is kept for a day
        RDAP_CACHE[domain] = {"age_days": age_days, "expires": time.time() + (86400 if age_days is not None else 600)}
        return age_days

    @classmethod
    async def analyze_url(cls, url_item: Dict[str, str]) -> Dict[str, Any]:
        url = url_item["url"]
        display_text = url_item.get("display")

        # Handle UPI Direct Payment URLs (upi://pay?...)
        is_upi = url.lower().startswith("upi://")
        upi_params = {}
        if is_upi:
            try:
                parsed_upi = urllib.parse.urlparse(url)
                qs = urllib.parse.parse_qs(parsed_upi.query)
                upi_params = {
                    "payee_vpa": qs.get("pa", [None])[0],
                    "payee_name": qs.get("pn", [None])[0],
                    "amount": qs.get("am", [None])[0],
                    "transaction_note": qs.get("tn", [None])[0],
                    "currency": qs.get("cu", ["INR"])[0]
                }
            except Exception:
                pass

            payee = upi_params.get("payee_vpa") or upi_params.get("payee_name") or "Direct UPI Merchant"
            amount_str = f" of ₹{upi_params.get('amount')}" if upi_params.get("amount") else ""
            return {
                "url": url,
                "display_text": display_text,
                "domain": f"UPI ({payee})",
                "is_shortener": False,
                "is_dynamic_qr": False,
                "is_upi": True,
                "upi_params": upi_params,
                "suspicious_tld": False,
                "domain_age_days": None,
                "domain_age_verified": False,
                "entropy": 0.0,
                "mismatch": False,
                "impersonated_brand": None,
                "excessive_subdomains": False,
                "is_official": False,
                "lure_words": [],
                "risk_contribution": f"Direct UPI Payment Request{amount_str} to {payee}"
            }

        parsed = parse_url(url)
        domain = parsed.host
        registered = parsed.registered_domain

        is_shortener = registered in KNOWN_SHORTENERS
        is_dynamic_qr = registered in DYNAMIC_QR_SERVICES
        suspicious_tld = domain.rsplit(".", 1)[-1] in SUSPICIOUS_TLDS
        entropy = round(shannon_entropy(domain), 2)
        official = is_official(parsed)
        brand = impersonated_brand(parsed)
        brand = (brand.upper() if len(brand) <= 5 and brand not in ("apple", "paytm") else brand.capitalize()) or None
        lures = [] if official else lure_words(parsed)
        excessive_subdomains = len(parsed.subdomain.split(".")) > 2

        # The visible text shows one website, the link opens another
        mismatch = False
        if display_text and ("http" in display_text.lower() or "www." in display_text.lower()):
            shown = parse_url(display_text.strip()).registered_domain
            mismatch = bool(shown) and " " not in shown and shown != registered

        # Only real domain names have a registration date
        domain_age_days = None
        if not parsed.is_ip and "." in registered:
            domain_age_days = await cls.query_rdap_domain_age(registered)

        # Risk signals calculation
        risk_reasons = []
        if brand:
            risk_reasons.append(f"Impersonated Brand Alert: Typosquatting target ({brand}) on unverified domain")
        if len(lures) >= 2:
            risk_reasons.append(f"Website name is made of bait words ({', '.join(lures)})")
        if is_shortener:
            risk_reasons.append("URL obfuscated using link shortener")
        if is_dynamic_qr:
            risk_reasons.append("Dynamic QR redirector: Destination can be modified post-print")
        if suspicious_tld:
            risk_reasons.append("Domain uses high-risk TLD")
        if mismatch:
            risk_reasons.append(f"Link target ({domain}) differs from display text ({display_text})")
        if domain_age_days is not None and domain_age_days < 14:
            risk_reasons.append(f"New domain: registered only {domain_age_days} days ago")
        if entropy > 3.8 and not official:
            risk_reasons.append(f"Random-looking website name (entropy {entropy})")
        if excessive_subdomains:
            risk_reasons.append(f"Excessive subdomain nesting ({len(parsed.subdomain.split('.'))} levels) - deceptive link masking")

        risk_contribution = ", ".join(risk_reasons) if risk_reasons else "Normal URL characteristics"

        return {
            "url": url,
            "display_text": display_text,
            "domain": domain,
            "is_shortener": is_shortener,
            "is_dynamic_qr": is_dynamic_qr,
            "is_upi": False,
            "upi_params": None,
            "suspicious_tld": suspicious_tld,
            "domain_age_days": domain_age_days,
            "domain_age_verified": domain_age_days is not None,
            "entropy": entropy,
            "mismatch": mismatch,
            "impersonated_brand": brand,
            "excessive_subdomains": excessive_subdomains,
            "is_official": official,
            "lure_words": lures,
            "risk_contribution": risk_contribution
        }

url_engine = URLEngineService()
