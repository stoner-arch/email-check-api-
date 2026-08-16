import re

import dns.resolver

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
MIN_EMAIL_LEN = 6
MAX_EMAIL_LEN = 254


def validate_format(email: str) -> bool:
    if not MIN_EMAIL_LEN <= len(email) <= MAX_EMAIL_LEN:
        return False
    return bool(EMAIL_RE.match(email))


def lookup_mx(domain: str) -> list[dict]:
    resolver = dns.resolver.Resolver(configure=False)
    resolver.nameservers = ["1.1.1.1", "8.8.8.8"]
    resolver.lifetime = 5.0
    try:
        answers = resolver.resolve(domain, "MX")
    except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN, dns.resolver.NoNameservers):
        return []
    except Exception:
        return []
    records = []
    for rdata in answers:
        exchange = str(rdata.exchange)
        if exchange == ".":
            records.append({"host": "null-mx", "priority": rdata.preference})
        else:
            records.append({"host": exchange.rstrip("."), "priority": rdata.preference})
    records.sort(key=lambda r: r["priority"])
    return records


def check_email(email: str) -> dict:
    email = email.strip().lower()
    format_valid = validate_format(email)
    domain = email.rsplit("@", 1)[-1] if "@" in email else ""
    mx_records = lookup_mx(domain) if format_valid and domain else []
    if format_valid and mx_records:
        if any(r["host"] == "null-mx" for r in mx_records):
            deliverability = "no_mail"
            note = "Domain explicitly blocks mail (null MX record)."
        else:
            deliverability = "good"
            note = "Domain accepts mail (MX records found)."
    elif format_valid:
        deliverability = "unknown"
        note = "Format is valid but the domain has no mail (MX) records — likely undeliverable."
    else:
        deliverability = "invalid"
        note = "Email address format is invalid."
    return {
        "email": email,
        "format_valid": format_valid,
        "domain": domain,
        "mx_records": mx_records,
        "mx_available": bool(mx_records),
        "deliverability": deliverability,
        "note": note,
    }
