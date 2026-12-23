"""
ThreatScanAI: URL features shared by model training and the live app.

ml_training/train_url_model.py and url_ml_model.py both call extract_features(). Keep it that way: when the
two computed features separately, the model scored 95.5% on the dataset but only 66.5% inside the app.
Every feature comes from the text of the URL alone, so it needs no network and no paid data source.

"www." is ignored on purpose. In the training data safe links usually have it and phishing links usually do
not, which is a habit of how that data was collected, not a sign of danger.
"""

import ipaddress
import math
import re
from typing import Dict, List, NamedTuple
from urllib.parse import urlsplit

KNOWN_SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "is.gd", "buff.ly", "ow.ly",
    "cutt.ly", "shorturl.at", "rb.gy", "tiny.cc", "goo.gl", "rebrand.ly"
}

SUSPICIOUS_TLDS = {
    "xyz", "top", "buzz", "club", "tk", "ml", "ga", "cf", "gq", "work", "icu", "fun",
    "online", "rest", "vip", "monster", "cyou", "cfd", "click"
}

# Country domains registered one level deeper: example.co.in, example.gov.uk
_SECOND_LEVEL = {"co", "com", "org", "net", "gov", "edu", "ac", "nic", "gob", "go", "or", "ne", "bank", "res"}

# Brand -> the domains it really uses. A brand name on any other domain is treated as impersonation.
OFFICIAL_BRAND_DOMAINS = {
    "paypal": {"paypal.com", "paypal.me"},
    "google": {"google.com", "google.co.in", "google.co.uk", "googleapis.com", "googleblog.com", "googleusercontent.com"},
    "sbi": {"sbi.co.in", "onlinesbi.sbi", "onlinesbi.com", "sbicard.com", "sbi.bank.in"},
    "hdfc": {"hdfcbank.com", "hdfc.com", "hdfclife.com", "hdfcergo.com", "hdfc.bank.in", "hdfcfund.com"},
    "icici": {"icicibank.com", "icici.com", "icicidirect.com", "icicilombard.com", "iciciprulife.com", "icici.bank.in"},
    "paytm": {"paytm.com", "paytm.in", "paytmbank.com", "paytmmall.com"},
    "apple": {"apple.com", "icloud.com"},
    "netflix": {"netflix.com"},
    "amazon": {"amazon.com", "amazon.in", "amazon.co.uk", "amazon.de", "amazonaws.com", "amazonpay.in"},
    "microsoft": {"microsoft.com", "microsoftonline.com", "live.com", "office.com", "outlook.com"},
    "facebook": {"facebook.com", "fb.com"},
    "whatsapp": {"whatsapp.com", "wa.me"},
    "flipkart": {"flipkart.com"},
}
_BRAND_LOOKALIKES = {
    "paypal": ("paypa1", "pay-pal"), "google": ("g00gle", "go0gle"), "apple": ("app1e",),
    "netflix": ("netf1ix",), "amazon": ("amaz0n",), "microsoft": ("micr0soft", "rnicrosoft"),
}

# Large, long-established sites. The model reads only the text of a URL, so it needs help with these.
_WELL_KNOWN = {
    "github.com", "gitlab.com", "stackoverflow.com", "wikipedia.org", "youtube.com", "linkedin.com", "instagram.com",
    "x.com", "twitter.com", "reddit.com", "zoom.us", "chatgpt.com", "openai.com", "claude.ai", "mozilla.org",
    "python.org", "npmjs.com", "irctc.co.in", "indiapost.gov.in", "uidai.gov.in", "incometax.gov.in",
    "epfindia.gov.in", "npci.org.in", "phonepe.com", "axisbank.com", "kotak.com", "zomato.com", "swiggy.com",
    "myntra.com", "airtel.in", "jio.com", "fedex.com", "dhl.com", "bluedart.com",
}
OFFICIAL_DOMAINS = _WELL_KNOWN.union(*OFFICIAL_BRAND_DOMAINS.values())
# Anyone can publish on these, so being on an official domain proves nothing here
_USER_CONTENT_HOSTS = {
    "sites.google.com", "docs.google.com", "drive.google.com", "script.google.com", "storage.cloud.google.com",
    "forms.office.com", "sway.office.com", "onedrive.live.com", "gist.github.com",
}
_USER_CONTENT_DOMAINS = {"amazonaws.com", "googleapis.com", "googleusercontent.com"}
_REDIRECT_PATHS = ("/url", "/redirect", "/amp/")  # google.com/url?q=... opens any website

_LOGIN_WORDS = ("login", "signin", "sign-in", "log-in", "verify", "verif", "secure", "account", "update", "confirm",
                "banking", "password", "webscr", "wallet", "support", "billing", "invoice", "suspend", "unlock",
                "recover", "kyc")
_URL_BRANDS = ("paypal", "apple", "google", "amazon", "microsoft", "netflix", "facebook", "instagram", "whatsapp",
               "ebay", "chase", "wellsfargo", "dropbox", "linkedin", "outlook", "office365", "icloud", "sbi", "hdfc",
               "icici", "paytm", "dhl", "fedex", "usps")
_FREE_HOSTS = ("000webhostapp", "webcindario", "firebaseapp", "web.app", "appspot", "weebly", "wixsite", "blogspot",
               "wordpress", "github.io", "netlify", "herokuapp", "sharepoint", "codesandbox", "yolasite",
               "godaddysites", "app.link")
# A domain made of these words is bait: real banks do not put "login" or "refund" in the domain name
_LURE_WORDS = {"bank", "kyc", "upi", "refund", "login", "signin", "verify", "verification", "prize", "claim", "reward",
               "rewards", "gift", "lottery", "secure", "security", "account", "wallet", "netbanking", "update",
               "unlock", "suspended", "redelivery"}

FEATURE_DESCRIPTIONS: Dict[str, str] = {
    "url_length": "length of the link",
    "host_length": "length of the website name",
    "path_length": "length of the part after the website name",
    "query_length": "length of the part after '?'",
    "is_ip": "a raw IP address instead of a website name",
    "host_dots": "number of dots in the website name",
    "path_dots": "number of dots after the website name",
    "host_hyphens": "number of hyphens in the website name",
    "path_hyphens": "number of hyphens after the website name",
    "underscores": "number of underscores",
    "path_slashes": "how many folders deep the link goes",
    "query_params": "number of parameters",
    "has_at": "an '@' that can hide the real website",
    "percent_codes": "number of encoded characters",
    "host_digit_ratio": "share of digits in the website name",
    "path_digit_ratio": "share of digits after the website name",
    "subdomains": "number of subdomains",
    "subdomain_length": "length of the subdomain part",
    "name_length": "length of the registered name",
    "name_entropy": "how random the registered name looks",
    "path_entropy": "how random the rest of the link looks",
    "longest_word": "longest word after the website name",
    "is_shortener": "a link shortener",
    "suspicious_tld": "a cheap, often abused ending such as .xyz or .top",
    "is_com": "a .com address",
    "is_country_tld": "a country ending such as .in",
    "login_words": "words such as login, verify or account",
    "brand_out_of_place": "a brand name where it does not belong",
    "free_hosting": "a free website builder",
    "has_port": "an unusual port number",
    "double_slash": "a second '//' in the link",
    "file_extension": "a file such as .php or .exe",
    "is_punycode": "look-alike letters from another alphabet",
    "vowel_ratio": "how readable the registered name is",
    "is_https": "whether the link uses https",
}
FEATURE_NAMES: List[str] = list(FEATURE_DESCRIPTIONS)


class ParsedURL(NamedTuple):
    scheme: str
    host: str               # lower case, without port, login part or "www."
    path: str
    query: str
    registered_domain: str  # example.co.in for shop.example.co.in; the address itself for an IP
    subdomain: str
    is_ip: bool
    has_port: bool


def _is_ip(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return bool(re.fullmatch(r"0x[0-9a-f]+|\d+", host))  # http://3232235777/ is an IP address too


def parse_url(url: str) -> ParsedURL:
    url = url.strip()
    if "://" not in url:
        url = f"http://{url}"
    try:
        parts = urlsplit(url)
        host = (parts.hostname or "").rstrip(".")
    except ValueError:  # malformed, e.g. a broken IPv6 address
        return ParsedURL("", "", "", "", "", "", False, False)
    if host.startswith("www."):
        host = host[4:]
    ip = _is_ip(host)
    registered, subdomain = host, ""
    if not ip:
        labels = host.split(".")
        size = 3 if len(labels) > 2 and len(labels[-1]) == 2 and labels[-2] in _SECOND_LEVEL else 2
        registered, subdomain = ".".join(labels[-size:]), ".".join(labels[:-size])
    return ParsedURL(parts.scheme.lower(), host, parts.path, parts.query, registered, subdomain, ip,
                     bool(re.search(r":\d+$", parts.netloc)))


def shannon_entropy(text: str) -> float:
    if not text:
        return 0.0
    shares = [text.count(c) / len(text) for c in dict.fromkeys(text)]
    return -sum(p * math.log2(p) for p in shares)


def _owned_by_brand(p: ParsedURL) -> bool:
    return (p.registered_domain in OFFICIAL_DOMAINS
            or bool(re.fullmatch(r"google\.(com|co)\.[a-z]{2}", p.registered_domain)))


def is_official(p: ParsedURL) -> bool:
    return (_owned_by_brand(p) and p.host not in _USER_CONTENT_HOSTS
            and p.registered_domain not in _USER_CONTENT_DOMAINS and not p.path.startswith(_REDIRECT_PATHS))


def impersonated_brand(p: ParsedURL) -> str:
    """The brand this website name pretends to be, or an empty string."""
    if _owned_by_brand(p):
        return ""
    # Short names must stand alone ("sbi" in sbi-kyc.xyz, not in "busbies.com"); longer ones may start a word
    words = [w for w in re.split(r"[^a-z0-9]+", p.host) if w]
    for brand in OFFICIAL_BRAND_DOMAINS:
        names = (brand,) + _BRAND_LOOKALIKES.get(brand, ())
        for name in names:
            if "-" in name:
                hit = name in p.host
            elif len(brand) <= 3:
                hit = name in words
            else:
                hit = any(w.startswith(name) for w in words)
            if hit:
                return brand
    return ""


def lure_words(p: ParsedURL) -> List[str]:
    return sorted({w for w in re.split(r"[^a-z]+", p.host) if w in _LURE_WORDS})


def extract_features(url: str) -> Dict[str, float]:
    """One row of model input. Used for training and for live scans."""
    p = parse_url(url)
    tail = f"{p.path}?{p.query}".lower() if p.query else p.path.lower()
    whole = p.host + tail
    name = p.registered_domain.split(".")[0]
    tld = p.host.rsplit(".", 1)[-1]
    words = [w for w in re.split(r"[^a-z0-9]+", tail) if w]
    values = (
        len(whole), len(p.host), len(p.path), len(p.query), p.is_ip,
        p.host.count("."), tail.count("."), p.host.count("-"), tail.count("-"), whole.count("_"),
        p.path.count("/"), p.query.count("="), "@" in url[8:], tail.count("%"),
        sum(c.isdigit() for c in p.host) / max(1, len(p.host)),
        sum(c.isdigit() for c in tail) / max(1, len(tail)),
        len([s for s in p.subdomain.split(".") if s]), len(p.subdomain),
        len(name), shannon_entropy(name), shannon_entropy(tail), max((len(w) for w in words), default=0),
        p.registered_domain in KNOWN_SHORTENERS, tld in SUSPICIOUS_TLDS, tld == "com", len(tld) == 2,
        sum(w in whole for w in _LOGIN_WORDS),
        any(b in f"{p.subdomain}/{tail}" or (b in name and name != b) for b in _URL_BRANDS),
        any(h in p.host for h in _FREE_HOSTS),
        p.has_port, "//" in p.path, bool(re.search(r"\.(php|html?|aspx?|exe|apk|zip|js)$", p.path.lower())),
        "xn--" in p.host, sum(c in "aeiou" for c in name) / max(1, len(name)), p.scheme == "https",
    )
    return dict(zip(FEATURE_NAMES, map(float, values), strict=True))
