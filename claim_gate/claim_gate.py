"""Two checks taken from a second system: an agent that writes emails to schools about a typing course.

1. check_claims: the agent may only say something about a school if it gives the page and a literal
   quote. This code downloads the page and rejects the mail if the quote is not there.
2. check_before_sending: a mail can only be sent if the owner has seen exactly this text, not longer
   than 3 days ago.

Shortened from the live script (scholen.py, about 800 lines) and translated. Left out: school list,
holiday calendar, price and wording rules, SMTP. No school data is included.
"""
import datetime as dt
import hashlib, html, re, urllib.parse, urllib.request

MAX_PER_DAY = 15
MAX_AGE_DAYS = 3
TIME_WORDS = r"(?i)\b(net|zojuist|vandaag|gisteren|deze week|onlangs|pas geleden|binnenkort)\b"


def host(url):
    name = urllib.parse.urlparse(url if "://" in url else "https://" + url).hostname or ""
    return name.lower().removeprefix("www.")


def normalise(text):
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("\u00a0", " ")):
        text = text.replace(a, b)
    return re.sub(r"\s+", " ", text).strip().lower()


def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=20) as r:
        return r.read(1_500_000).decode(r.headers.get_content_charset() or "utf-8", errors="replace")


def visible_text(url, fetch=download):
    """Text a visitor can read. An unreachable page gives an empty text, so its quotes are rejected."""
    try:
        page = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", fetch(url))
    except Exception:
        return ""
    return normalise(html.unescape(re.sub(r"<[^>]+>", " ", page)))


def without_quotes(text):
    return re.sub(r"'[^']*'|\"[^\"]*\"|“[^”]*”|‘[^’]*’", " ", text)


def check_claims(mail_text, claims, school_website, fetch=download):
    """claims: [{"sentence": ..., "source": url, "quote": ...}]. Returns a list of errors; empty = approved."""
    errors = []
    if not claims:
        errors.append("no claims: write at least one sentence about this school, with a source")
    for c in claims:
        sentence, source, quote = (str(c.get(k, "")).strip() for k in ("sentence", "source", "quote"))
        short = sentence[:40]
        if not sentence or sentence not in mail_text:
            errors.append(f"claim is not literally in the mail: {short}")
        if host(source) != host(school_website):
            errors.append(f"source of '{short}' is not a page of the school: {source[:60]}")
        elif len(quote.split()) < 5:
            errors.append(f"quote for '{short}' is missing or too short: copy at least 5 words")
        elif normalise(quote) not in visible_text(source, fetch):
            errors.append(f"the quote for '{short}' is not on {source[:60]}")
        if re.search(TIME_WORDS, without_quotes(sentence)):
            errors.append(f"time word in '{short}': websites are not dated")
    return errors


def fingerprint(mail):
    return hashlib.sha1((mail["subject"] + mail["text"]).encode("utf-8")).hexdigest()[:12]


def show_to_owner(mail, today):
    """Called when the overview is mailed to the owner: remembers exactly what they saw."""
    mail["seen_fingerprint"] = fingerprint(mail)
    mail["seen_on"] = today.isoformat()


def check_before_sending(mail, today, sent_today=0):
    """Last gate. Returns the reason to refuse, or None. Runs after the owner typed 'verstuur' (send)."""
    if mail.get("seen_fingerprint") != fingerprint(mail):
        return "REFUSED: the owner has not seen this exact text"
    if (today - dt.date.fromisoformat(mail["seen_on"])).days > MAX_AGE_DAYS:
        return f"REFUSED: older than {MAX_AGE_DAYS} days, make a new mail"
    if sent_today >= MAX_PER_DAY:
        return f"REFUSED: already {sent_today} mails today"
    return None
