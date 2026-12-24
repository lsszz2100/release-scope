"""Find personal data in text: national IDs, cards, phone numbers, home paths, emails.

A pattern alone would flag every long number, so each rule also has a validator
that uses a checksum, a calendar date, a nearby keyword or known dummy values.
"""

import re
from bisect import bisect_right
from datetime import date


def _digits(value: str):
    return [int(c) for c in value if c in "0123456789"]


def luhn(value: str) -> bool:
    total = 0
    for i, d in enumerate(reversed(_digits(value))):
        if i % 2:
            d = d * 2 - 9 if d > 4 else d * 2
        total += d
    return total % 10 == 0


def _real_date(year: int, month: int, day: int) -> bool:
    try:
        return date(1880, 1, 1) <= date(year, month, day) <= date.today()
    except ValueError:
        return False


def is_card(value: str, line: str) -> bool:
    d = _digits(value)
    if len(set(d)) < 4 or not luhn(value):
        return False
    text = "".join(map(str, d))
    # Numbers payment providers publish for testing.
    return text not in {
        "4242424242424242", "4111111111111111", "4000056655665556",
        "5555555555554444", "5105105105105100", "2223003122003222",
        "378282246310005", "371449635398431", "6011111111111117",
        "4012888888881881", "3530111333300000", "3566002020360505",
    }


def is_korean_rrn(value: str, line: str) -> bool:
    """Resident registration number: real birth date and a valid century digit.

    Numbers issued since October 2020 no longer carry a check digit, so the
    checksum cannot be used to reject a candidate.
    """
    d = _digits(value)
    century = {1: 1900, 2: 1900, 3: 2000, 4: 2000, 5: 1900,
               6: 1900, 7: 2000, 8: 2000}.get(d[6])
    if century is None or len(set(d[7:])) == 1:
        return False
    return _real_date(century + d[0] * 10 + d[1], d[2] * 10 + d[3], d[4] * 10 + d[5])


def is_chinese_id(value: str, line: str) -> bool:
    if not _real_date(int(value[6:10]), int(value[10:12]), int(value[12:14])):
        return False
    weights = (7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2)
    total = sum(int(c) * w for c, w in zip(value, weights))
    return "10X98765432"[total % 11] == value[17].upper()


def is_my_number(value: str, line: str) -> bool:
    """Japanese individual number. One in ten random numbers passes the check
    digit, so a nearby keyword is required too."""
    if not re.search(r"my[ _-]?number|マイナンバー|個人番号|kojin[ _-]?bango", line, re.I):
        return False
    d = _digits(value)
    if len(set(d)) == 1:
        return False
    total = 0
    for n, p in enumerate(reversed(d[:11]), start=1):
        total += p * (n + 1 if n <= 6 else n - 5)
    rest = total % 11
    return d[11] == (0 if rest <= 1 else 11 - rest)


def is_taiwan_id(value: str, line: str) -> bool:
    code = "ABCDEFGHJKLMNPQRSTUVXYWZIO".index(value[0]) + 10
    d = [code // 10, code % 10] + _digits(value[1:])
    if len(set(d[3:])) == 1:
        return False
    weights = (1, 9, 8, 7, 6, 5, 4, 3, 2, 1, 1)
    return sum(a * b for a, b in zip(d, weights)) % 10 == 0


def is_us_ssn(value: str, line: str) -> bool:
    if not re.search(r"ssn|social.?security", line, re.I):
        return False
    area, group, serial = value.split("-")
    return (area not in ("000", "666") and area < "900" and group != "00"
            and serial != "0000" and value not in ("123-45-6789", "078-05-1120"))


def is_mobile(value: str, line: str) -> bool:
    d = _digits(value)
    tail = "".join(map(str, d[3:]))
    if len(set(tail)) <= 2:
        return False
    return tail not in ("12345678", "1234567", "87654321")


def is_cn_mobile(value: str, line: str) -> bool:
    return bool(re.search(r"phone|mobile|tel\b|手机|电话|手機|電話", line, re.I)) and is_mobile(value, line)


_EXAMPLE_HOST = re.compile(
    r"(^|\.)(example|test|invalid|localhost|local|yourdomain|domain|email|company|acme)(\.[a-z.]+)?$", re.I)
_ROLE = {"noreply", "no-reply", "git", "user", "username", "you", "your", "name", "me",
         "someone", "example", "test", "foo", "bar", "support", "info", "security",
         "hello", "contact", "admin", "your-email", "your.email", "youremail"}


def is_personal_email(value: str, line: str) -> bool:
    local, _, host = value.rpartition("@")
    if local.lower() in _ROLE or _EXAMPLE_HOST.search(host):
        return False
    if host.lower() in ("users.noreply.github.com", "noreply.github.com"):
        return False
    # icon@2x.png and friends are file names.
    return host.rsplit(".", 1)[-1].lower() not in {
        "png", "jpg", "jpeg", "gif", "svg", "webp", "js", "ts", "css", "json", "py"}


_PLACEHOLDER_USER = {
    "user", "username", "you", "yourname", "your_name", "your-name", "name", "me", "runner",
    "public", "default", "shared", "ubuntu", "root", "node", "app", "vscode", "example",
    "test", "foo", "bar", "alice", "bob", "circleci", "jovyan", "linuxbrew", "ec2-user"}


def is_home_path(value: str, line: str) -> bool:
    name = re.split(r"[\\/]+", value.rstrip("\\/"))[-1]
    return name.lower() not in _PLACEHOLDER_USER and not name.startswith((".", "x" * 3))


# Every number rule needs at least nine digits, separated by one character at most.
_DIGIT_RUN = re.compile(r"\d(?:[ -]?\d){8}", re.ASCII)
# Numbers must not be glued to other digits, letters, or a decimal point.
_L = r"(?<![\w.-])"
_R = r"(?![\w-]|\.\d)"


# ASCII only: the validators read ASCII digits, and Korean or Japanese text may
# touch a number directly without hiding it.
NUMBER_RULES = [
    # Phones first: "010 1111 2222 4000 ..." must not start a card at "1111".
    ("korean-mobile-number", re.compile(
        r"(?<![\w.-])(?:\+82[ -]?10|010)(?P<p>[ -])\d{4}(?P=p)\d{4}" + _R, re.ASCII), is_mobile),
    ("japanese-mobile-number", re.compile(_L + r"0[789]0-\d{4}-\d{4}" + _R, re.ASCII), is_mobile),
    ("korean-resident-number", re.compile(_L + r"\d{6}-[1-8]\d{6}" + _R, re.ASCII), is_korean_rrn),
    ("chinese-resident-id", re.compile(_L + r"[1-9]\d{16}[\dXx]" + _R, re.ASCII), is_chinese_id),
    ("taiwanese-national-id", re.compile(_L + r"[A-Z][1289]\d{8}" + _R, re.ASCII), is_taiwan_id),
    ("japanese-my-number", re.compile(_L + r"\d{4}[ -]?\d{4}[ -]?\d{4}" + _R, re.ASCII), is_my_number),
    ("us-social-security-number", re.compile(_L + r"\d{3}-\d{2}-\d{4}" + _R, re.ASCII), is_us_ssn),
    ("payment-card", re.compile(
        _L + r"(?:[2-6]\d{3}(?P<s>[ -]?)\d{4}(?P=s)\d{4}(?P=s)\d{4}|3[47]\d{2}[ -]?\d{6}[ -]?\d{5})" + _R, re.ASCII),
     is_card),
    ("chinese-mobile-number", re.compile(_L + r"1[3-9]\d{9}" + _R, re.ASCII), is_cn_mobile),
]
HOME_PATH = re.compile(
    r"(?:\b[A-Za-z]:(?:\\\\|\\|/)Users(?:\\\\|\\|/)|(?<![\w.])/(?:home|Users)/)[\w.-]+")
EMAIL = re.compile(
    r"(?<![\w.+/:-])[A-Za-z0-9][A-Za-z0-9._%+-]*@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b")
RULE_NAMES = [name for name, _, _ in NUMBER_RULES] + ["home-path", "email-address"]


def find_personal_data(text, emails=False):
    """Return sorted (line number, rule) pairs. Matched values are never returned."""
    starts = [0] + [m.end() for m in re.finditer("\n", text)]

    def line_at(offset):
        number = bisect_right(starts, offset)
        end = starts[number] if number < len(starts) else len(text)
        return number, starts[number - 1], text[starts[number - 1]:end]

    found = set()
    run = _DIGIT_RUN.search(text)
    while run:
        number, begin, line = line_at(run.start())
        rest = line
        for rule, pattern, valid in NUMBER_RULES:
            hits = [m.span() for m in pattern.finditer(rest) if valid(m.group(), line)]
            if hits:
                found.add((number, rule))
                # Blank them out: reported once, and cannot hide the next number.
                pieces, at = [], 0
                for start, end in hits:
                    pieces += [rest[at:start], "\0" * (end - start)]
                    at = end
                rest = "".join(pieces) + rest[at:]
        run = _DIGIT_RUN.search(text, begin + len(line))
    others = [("home-path", HOME_PATH, is_home_path)]
    if emails:
        others.append(("email-address", EMAIL, is_personal_email))
    for rule, pattern, valid in others:
        for match in pattern.finditer(text):
            number, _, line = line_at(match.start())
            if valid(match.group(), line):
                found.add((number, rule))
    return sorted(found)
