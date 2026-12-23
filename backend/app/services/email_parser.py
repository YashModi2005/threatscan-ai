import re
from typing import Dict, Any, List

from app.services.url_features import parse_url


def _domain(address: str) -> str:
    """mail.example.co.in and example.co.in belong to the same owner."""
    return parse_url(address.rsplit("@", 1)[-1]).registered_domain if "@" in address else ""

class EmailParserService:
    @staticmethod
    def parse_raw_email(raw_text: str) -> Dict[str, Any]:
        """
        Parses raw email header block or full email to extract From, Reply-To,
        Return-Path, Received chain, and detect spoofing indicators.
        """
        lines = raw_text.splitlines()
        headers = {}
        received_hops = []
        current_header = None

        for line in lines:
            if not line.strip():
                # A blank line ends the headers. The app puts typed From/Subject lines and a blank line in front
                # of a pasted email, so with only those two seen, the real headers may still follow.
                if headers.keys() - {"from", "subject"}:
                    break
                continue
            
            if re.match(r'^[A-Za-z0-9\-]+:', line):
                parts = line.split(':', 1)
                header_name = parts[0].strip().lower()
                header_val = parts[1].strip()
                # The first one counts: a "Reply-To:" line typed in the message body must not replace the real header
                headers.setdefault(header_name, header_val)
                current_header = header_name
                if header_name == 'received':
                    received_hops.append(header_val)
            elif current_header and (line.startswith(' ') or line.startswith('\t')):
                headers[current_header] += " " + line.strip()

        from_header = headers.get('from', '')
        reply_to = headers.get('reply-to', '')
        return_path = headers.get('return-path', '')

        # Regex to extract email addresses
        # The lookbehind starts matches only at a token boundary: without it a long header with no '@'
        # is rescanned from every position (quadratic, ~95 s for a 100 KB From: line)
        email_regex = r'(?<![\w.-])[\w.-]+@[\w.-]+\.\w+'
        # The real sender is the <address>; a display name like "service@paypal.com" is attacker-chosen text
        angle = re.search(r'<([^<>]+)>', from_header)
        from_emails = (re.findall(email_regex, angle.group(1)) if angle else []) or re.findall(email_regex, from_header)
        reply_emails = re.findall(email_regex, reply_to)
        return_emails = re.findall(email_regex, return_path)

        from_addr = from_emails[0] if from_emails else from_header
        reply_addr = reply_emails[0] if reply_emails else reply_to
        return_addr = return_emails[0] if return_emails else return_path

        mismatches = []

        # 1. Display Name vs Actual Address mismatch
        display_name_match = re.search(r'^"?([^"<]+)"?\s*<', from_header)
        if display_name_match:
            display_name = display_name_match.group(1).strip()
            display_emails = re.findall(email_regex, display_name)
            if display_emails and display_emails[0].lower() != from_addr.lower():
                mismatches.append({
                    "field": "From Display Name",
                    "from_val": display_name,
                    "target_val": from_addr,
                    "issue": f"Display name contains address '{display_emails[0]}' which differs from actual sender '{from_addr}'",
                    "severity": "High"
                })

        # 2. Reply-To != From Address
        if reply_addr and from_addr and reply_addr.lower() != from_addr.lower():
            if _domain(from_addr) != _domain(reply_addr):
                mismatches.append({
                    "field": "Reply-To Header",
                    "from_val": from_addr,
                    "target_val": reply_addr,
                    "issue": f"Replies will be sent to '{reply_addr}' (different domain than '{from_addr}')",
                    "severity": "High"
                })

        # 3. Return-Path != From Address
        if return_addr and from_addr and _domain(return_addr) != _domain(from_addr):
            mismatches.append({
                "field": "Return-Path Header",
                "from_val": from_addr,
                "target_val": return_addr,
                "issue": f"Bounces/Return-Path '{return_addr}' mismatches sender '{from_addr}'",
                "severity": "Low"  # normal for newsletters and companies that use a mailing service
            })

        # SPF / DMARC Status Parsing
        # e.g. "Authentication-Results: mx.google.com; spf=fail ...; dkim=pass; dmarc=fail" or "Received-SPF: Fail (...)"
        results = f"{headers.get('authentication-results', '')} {headers.get('arc-authentication-results', '')}".lower()
        received_spf = headers.get('received-spf', '').lower()
        spf = re.search(r'\bspf\s*=\s*(\w+)', results) or re.match(r'\s*(\w+)', received_spf)
        spf_status = {"pass": "PASS", "fail": "FAIL", "softfail": "FAIL"}.get(spf.group(1) if spf else "", "NEUTRAL")
        dmarc = re.search(r'\bdmarc\s*=\s*(\w+)', results)
        dmarc_status = {"pass": "PASS", "fail": "FAIL"}.get(dmarc.group(1) if dmarc else "", "NONE")

        if spf_status == "FAIL" and dmarc_status != "PASS":  # forwarded mail fails SPF but still passes DMARC
            mismatches.append({
                "field": "SPF Verification",
                "from_val": from_addr,
                "target_val": "SPF Record",
                "issue": "Sender server failed SPF domain authentication check",
                "severity": "High"
            })

        if dmarc_status == "FAIL":
            mismatches.append({
                "field": "DMARC Verification",
                "from_val": from_addr,
                "target_val": "DMARC Policy",
                "issue": "The sender's domain does not confirm that it sent this email",
                "severity": "High"
            })

        return {
            "from_header": from_header or "Unknown Sender",
            "reply_to": reply_to or "None Specified",
            "return_path": return_path or "None Specified",
            "spf_status": spf_status,
            "dmarc_status": dmarc_status,
            "received_hops": len(received_hops) or 1,
            "mismatches": mismatches
        }

email_parser = EmailParserService()
