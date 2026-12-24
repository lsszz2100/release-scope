"""Samples are assembled at run time, so this file holds no realistic values."""

import unittest

import personal_data as pd
from release_scope import inspect_blob


def cn_id():
    body = "110105" + "19900307" + "482"
    for c in "0123456789X":
        if pd.is_chinese_id(body + c, ""):
            return body + c


def my_number():
    for c in "0123456789":
        if pd.is_my_number("48271936502" + c, "マイナンバー"):
            return "48271936502" + c


def tw_id():
    for c in "0123456789":
        if pd.is_taiwan_id("B14728360" + c, ""):
            return "B14728360" + c


def card():
    for c in "0123456789":
        if pd.luhn("453201928374650" + c):
            return "453201928374650" + c


RRN = "900307" + "-" + "1482736"
PHONE = "010" + "-" + "4827-1936"

HITS = [
    ("korean-resident-number", RRN),
    ("chinese-resident-id", cn_id()),
    ("taiwanese-national-id", tw_id()),
    ("japanese-my-number", "マイナンバー " + my_number()),
    ("us-social-security-number", "ssn: 412" + "-68-" + "9035"),
    ("payment-card", card()),
    ("korean-mobile-number", PHONE),
    ("japanese-mobile-number", "090" + "-" + "4827-1936"),
    ("chinese-mobile-number", "phone: 138" + "48271936"),
    ("home-path", "/home/" + "sangwoo/app"),
    ("home-path", "C:" + "\\Users\\" + "sangwoo\\app"),
    ("email-address", "sangwoo.k@" + "gmail.com"),
]

MISSES = [
    "version 1.2.3-4567890",
    "order 1234567890123456",
    "timestamp 1790000000000",
    "commit 9f86d081884c7d659a2feaa0c55ad015a3bf4f1b",
    "uuid 123e4567-e89b-12d3-a456-426614174000",
    "card 4242 4242 4242 4242",
    "call 010-1234-5678 or 010-0000-0000",
    "rrn 991332-1234567",
    "ssn 123-45-6789",
    "mail you@example.com, noreply@github.com",
    "logo@2x.png",
    "/home/user/app and /Users/runner/work",
    "git@github.com:owner/repo.git",
    "012345678901",
]


class PersonalDataTests(unittest.TestCase):
    def test_phone_before_a_spaced_card_does_not_hide_the_card(self):
        c = card()
        line = "010 " + "4827 " + "4936 " + " ".join(c[i:i + 4] for i in range(0, 16, 4))
        rules = {rule for _, rule in pd.find_personal_data(line)}
        self.assertEqual(rules, {"korean-mobile-number", "payment-card"})

    def test_detects_each_kind(self):
        for rule, text in HITS:
            with self.subTest(rule=rule):
                self.assertEqual(pd.find_personal_data(text, emails=True), [(1, rule)])

    def test_every_rule_has_a_sample(self):
        self.assertEqual({rule for rule, _ in HITS}, set(pd.RULE_NAMES))

    def test_look_alikes_stay_quiet(self):
        for text in MISSES:
            with self.subTest(text=text):
                self.assertEqual(pd.find_personal_data(text, emails=True), [])

    def test_line_numbers_in_a_larger_file(self):
        for filler in ("plain words", "", "İstanbul 한국어", "windows line\r"):
            text = "\n".join(part for _, sample in HITS for part in (filler, sample))
            expected = [(2 * i + 2, rule) for i, (rule, _) in enumerate(HITS)]
            self.assertEqual(pd.find_personal_data(text, emails=True), expected)

    def test_full_width_digits_do_not_crash(self):
        full_width = RRN.translate({ord("0") + i: 0xFF10 + i for i in range(10)})
        for text in (full_width, full_width[:7] + RRN[7] + full_width[8:], RRN[:-1] + full_width[-1], full_width[0] + RRN[1:]):
            with self.subTest(text=text):
                self.assertEqual(pd.find_personal_data(text), [])

    def test_numbers_touching_korean_text(self):
        self.assertEqual(pd.find_personal_data(f"번호{RRN}입니다"), [(1, "korean-resident-number")])
        self.assertEqual(pd.find_personal_data(f"전화{PHONE}로"), [(1, "korean-mobile-number")])

    def test_home_path_with_non_latin_name(self):
        for path in ("/home/" + "김철수/app", "C:" + "\\Users\\" + "田中\\app"):
            with self.subTest(path=path):
                self.assertEqual(pd.find_personal_data(path), [(1, "home-path")])

    def test_emails_are_opt_in(self):
        text = "sangwoo.k@" + "gmail.com"
        self.assertEqual(inspect_blob("a.txt", text.encode()), [])
        self.assertEqual(inspect_blob("a.txt", text.encode(), emails=True)[0]["rule"], "email-address")

    def test_values_are_not_reported(self):
        findings = inspect_blob("users.csv", f"id,rrn,phone\n1,{RRN},{PHONE}\n".encode())
        self.assertEqual([(f["rule"], f["line"]) for f in findings],
                         [("korean-mobile-number", 2), ("korean-resident-number", 2)])
        self.assertNotIn(RRN, repr(findings))
        self.assertNotIn(PHONE, repr(findings))


if __name__ == "__main__":
    unittest.main()
