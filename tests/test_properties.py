"""Random counterexample search. Runs only when `hypothesis` is installed:

    pip install hypothesis && python -m unittest discover -s tests
"""

import unittest
from datetime import date

import personal_data as pd

try:
    from hypothesis import given, settings, strategies as st
except ImportError:
    st = None


def digits(n):
    return st.text("0123456789", min_size=n, max_size=n)


def with_check_digit(body, valid):
    return next(body + c for c in "0123456789" if valid(body + c))


if st:
    phones = st.builds(lambda s, a, b: f"010{s}{a}{s}{b}", st.sampled_from(" -"), digits(4), digits(4)
                       ).filter(lambda v: pd.is_mobile(v, ""))
    cards = st.builds(
        lambda s, first, rest: s.join(
            with_check_digit(first + rest, pd.luhn)[i:i + 4] for i in range(0, 16, 4)),
        st.sampled_from(["", " ", "-"]), st.sampled_from("23456"), digits(14)
        ).filter(lambda v: pd.is_card(v, ""))
    residents = st.builds(
        lambda d, tail: d.strftime("%y%m%d") + "-" + ("1" if d.year < 2000 else "3") + tail,
        st.dates(date(1930, 1, 1), date(2020, 12, 31)), digits(6)
        ).filter(lambda v: pd.is_korean_rrn(v, ""))


@unittest.skipUnless(st, "hypothesis is not installed")
class Properties(unittest.TestCase):
    def test_any_text_is_handled(self):
        @settings(max_examples=500, deadline=None, database=None)
        @given(st.text(max_size=200) | st.text("0123456789 -+.X/\\\n\r@home마", max_size=200), st.booleans())
        def check(text, emails):
            for line, rule in pd.find_personal_data(text, emails):
                self.assertTrue(1 <= line <= text.count("\n") + 1)
                self.assertIn(rule, pd.RULE_NAMES)
        check()

    def test_neighbours_do_not_hide_a_number(self):
        @settings(max_examples=500, deadline=None, database=None)
        @given(st.lists(st.one_of(phones, cards, residents), min_size=2, max_size=5),
               st.sampled_from([" ", ", ", "/", "|", "\t"]))
        def check(values, separator):
            alone = {rule for v in values for _, rule in pd.find_personal_data(v)}
            together = {rule for _, rule in pd.find_personal_data(separator.join(values))}
            self.assertLessEqual(alone, together)
        check()

    def test_spaced_phone_then_spaced_card(self):
        @settings(max_examples=500, deadline=None, database=None)
        @given(phones, cards)
        def check(phone, number):
            line = phone.replace("-", " ") + " " + number
            rules = {rule for _, rule in pd.find_personal_data(line)}
            self.assertLessEqual({"korean-mobile-number", "payment-card"}, rules)
        check()
