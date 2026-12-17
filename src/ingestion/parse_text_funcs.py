
import re
import string
from html import unescape
from email.utils import parseaddr


# Fix: Separate email headers from body so header fields (e.g., <user@host>, SMTP metadata)
# do not pollute body content or HTML markup features
def split_headers_and_body(text: str) -> tuple[str, str]:
    """Split a raw email into (headers, body) at the first blank line."""
    parts = re.split(r'\r?\n\r?\n', text, maxsplit=1)
    if len(parts) == 2:
        return parts[0], parts[1]
    return "", text


# ================== Length of email related funcs ==================
def get_number_of_chars(text: str) -> int:
    """Return the number of characters of an email body, without counting spaces, empty lines, and tabs."""
    # Fix: Measure body characters only so SMTP headers do not inflate length
    _, body = split_headers_and_body(text)
    return len(re.sub(r"[\n\t\s]*", "", body))


def get_number_of_nonempty_lines(text: str) -> int:
    """Return the number of non-empty lines of an email body."""
    # Fix: Count actual non-empty lines instead of using len(set(...)) - 1,
    # which erroneously removed duplicate non-empty lines and undercounted when no blank lines existed
    _, body = split_headers_and_body(text)
    return sum(1 for line in body.splitlines() if line.strip())


def get_number_of_total_lines(text: str) -> int:
    # Fix: Count total lines in the email body consistently with get_number_of_nonempty_lines
    _, body = split_headers_and_body(text)
    return len(body.splitlines())


# ================== Time-related funcs ==================
def get_local_time_sent(text: str) -> int | None:
    """Get the (local) hour of the day the email was sent."""
    headers, _ = split_headers_and_body(text)
    # Fix: Support optional weekday prefix and 1- or 2-digit hours in RFC 2822 Date headers, and validate 0 <= hour < 24
    match = re.search(
        r'^Date:\s+(?:\w{3},\s+)?\d{1,2}\s+\w{3}\s+\d{4}\s+(\d{1,2}):\d{2}(?::\d{2})?',
        headers,
        re.MULTILINE | re.IGNORECASE
    )
    if not match:
        return None
    hour = int(match.group(1))
    return hour if 0 <= hour < 24 else None


def determine_day_bucket(time: int | None) -> int | None:
    match time:
        case None:
            return None
        case n if 4 <= n < 7:       # Very early
            return 1
        case n if 7 <= n < 11:      # Early
            return 2
        case n if 11 <= n < 17:     # Midday
            return 3
        case n if 17 <= n < 23:     # Late
            return 4
        case n if n == 23 or 0 <= n < 4:  # Very late
            return 5
        case _:
            return None


def get_weekday_sent(text: str) -> str | None:
    """Get the weekday the email was sent."""
    # Fix: Restrict Date header search to email headers to avoid matching forwarded messages in the body
    headers, _ = split_headers_and_body(text)
    date_matches = re.findall(
        r'^Date:\s+(\w{3}),\s+\d{1,2}\s+\w{3}\s+\d{4}',
        headers,
        re.MULTILINE | re.IGNORECASE
    )
    return date_matches[0] if len(date_matches) == 1 else None


# ================== Subject-related funcs ==================
def is_reply(text: str) -> bool:
    # Fix: Match 'Subject: Re:' case-insensitively inside headers only to avoid missing 'RE:' or matching body text
    headers, _ = split_headers_and_body(text)
    return bool(re.search(r'^Subject:\s*(?:\[[^\]]+\]\s*)?re:\s*', headers, re.MULTILINE | re.IGNORECASE))


def subject_non_ascii_ratio(text: str) -> float | None:
    """Return the ratio of non ASCII to total characters in the subject of the email."""
    headers, _ = split_headers_and_body(text)
    subject_matches = re.findall(r'^Subject:\s*(.*)$', headers, re.MULTILINE | re.IGNORECASE)
    if len(subject_matches) != 1:
        return None
    title = subject_matches[0]
    clean = title.replace(' ', '')
    total = len(clean)
    num_ascii = sum(1 for c in clean if ord(c) <= 127)
    return (total - num_ascii) / total if total else 0.0


def subject_capitalization_ratio(text: str) -> float | None:
    """Return the ratio of capital to total characters in the subject of the email."""
    # Fix: Search only email headers for Subject so forwarded messages in the body do not create false duplicates
    headers, _ = split_headers_and_body(text)
    subject_matches = re.findall(r'^Subject:\s*(.*)$', headers, re.MULTILINE | re.IGNORECASE)
    if len(subject_matches) != 1:
        return None

    title = subject_matches[0]
    total = len(title.replace(' ', ''))
    capitals = sum(1 for c in title if c.isupper())
    return capitals / total if total else 0.0


def subject_punctuation_density(text: str) -> float | None:
    """Return punctuation density (punctuation to total *words*) of subject. Remove 'Re: ' first."""
    # Fix: Search only headers for Subject and strip 'Re:' prefix case-insensitively
    headers, _ = split_headers_and_body(text)
    subject_matches = re.findall(r'^Subject:\s*(.*)$', headers, re.MULTILINE | re.IGNORECASE)
    if len(subject_matches) != 1:
        return None

    title = re.sub(r'(?i)\bre:\s*', '', subject_matches[0])
    total_words = len(title.split())
    num_puncs = sum(1 for c in title if c in ".,?!;:")
    return num_puncs / total_words if total_words else 0.0


# ================== Content-related funcs ==================
def number_of_links(text: str) -> int:
    """Count the number of links (and hyperlinks) contained in the email body."""
    # Fix: Count http links case-insensitively in the email body only
    _, body = split_headers_and_body(text)
    return body.lower().count("http")


def capitalization_frequency(text: str) -> float | None:
    """Number of words that are full capital, to total number of words in the body."""
    # Fix: Compute capitalization frequency on email body only
    _, body = split_headers_and_body(text)
    words = body.split()
    n_capitals = sum(1 for word in words if word.isupper())
    return n_capitals / len(words) if words else None


def perc_lines_beginning_greater_than(text: str) -> float | None:
    """Get the percentage of non-empty lines in the email body beginning with '>'."""
    # Fix: Inspect email body only so headers do not skew quoted-line percentage
    _, body = split_headers_and_body(text)
    total, count = 0, 0
    for line in (s for s in body.splitlines() if s.strip()):
        if line.startswith('>'):
            count += 1
        total += 1
    return count / total if total else None


def avg_word_length(words: list[str]) -> float | None:
    """Param: 'words' will be the body.split() result."""
    num = sum(len(word) for word in words)
    denom = len(words)
    return num / denom if denom else None


def unique_word_ratio(words: list[str]) -> float | None:
    """Unique words vs total words ratio. Param: 'words' will be the body.split() result."""
    total = len(words)
    unique = len(set(words))
    return unique / total if total else None


def punctuation_count(text: str) -> int:
    """Count the literal number of punctuation characters in the email body."""
    # Fix: Count punctuation on body only and avoid unnecessary intermediate string allocation
    _, body = split_headers_and_body(text)
    return sum(1 for char in body if char in string.punctuation)


# ================== Body structure & HTML ==================
def has_html(text: str) -> bool:
    # Fix: Check email body only for HTML tags
    _, body = split_headers_and_body(text)
    return '<html' in body.lower()


def html_tags_count(text: str) -> int:
    """Count how many closing HTML tags are present in the email body."""
    # Fix: Count closing HTML tags in the email body only
    _, body = split_headers_and_body(text)
    return body.count('</')


def img_tags_count(text: str) -> int:
    # Fix: Match <img tags with attributes case-insensitively in the body instead of literal '<img>'
    _, body = split_headers_and_body(text)
    return len(re.findall(r'<img\b', body, re.IGNORECASE))


def visible_to_markup_ratio(text: str) -> float:
    """Calculate the ratio of visible text characters to HTML markup characters in the body."""
    # Fix: Operate on body only so header angle brackets (<user@host>, <Message-ID>) are not treated as HTML markup,
    # and smooth denominator with +1 so plain-text emails do not collapse to 0.0
    _, body = split_headers_and_body(text)
    markup = re.findall(r'<[^>]+>', body)
    markup_length = sum(len(tag) for tag in markup)

    visible_text = re.sub(r'<[^>]+>', '', body)
    visible_text = unescape(visible_text)

    return len(visible_text) / (markup_length + 1)


# ================== Header-related funcs ==================
def return_path_and_from_align(text: str) -> bool:
    """Check whether the Return-Path and From email addresses match."""
    # Fix: Search only email headers for Return-Path and From
    headers, _ = split_headers_and_body(text)
    return_path = re.search(r"(?im)^Return-Path:\s*(.*?)\s*$", headers)
    from_header = re.search(r"(?im)^From:\s*(.*?)\s*$", headers)

    if not return_path or not from_header:
        return False

    return_addr = parseaddr(return_path.group(1))[1]
    from_addr = parseaddr(from_header.group(1))[1]

    return bool(return_addr and from_addr and
                return_addr.casefold() == from_addr.casefold())


