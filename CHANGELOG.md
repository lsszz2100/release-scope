# Release history

## 2027-01-02 — Unreleased

- Include staged paths outside the current subdirectory. A two-file regression now reports the sibling fixture once.

## 2027-01-01 — Unreleased

- Label --all results as tracked paths in HEAD and use singular nouns for counts of one. JSON and exit codes are unchanged.

- Isolate temporary Git repositories from global hooks and signing settings during regression tests.

## 2026-12-29 — v0.3.0

- `--range A..B` and `--range A...B`: inspect the files changed in a commit range (for example a pull request) from the tree at the end commit, instead of the staged snapshot.
- `--all`: inspect every file tracked in `HEAD` — run it once before making a private repository public.
- `--install-hook` / `--uninstall-hook`: install or remove a pre-commit hook that runs `release-scope` on staged changes. An existing hook is refused unless `--force` keeps it as `pre-commit.pre-release-scope`.
- Fixed staged checks run from a subdirectory: paths are now repository-relative and match `git diff`. All 34 tests passed (including 3 optional Hypothesis property tests).

## 2026-12-28 — Unreleased

- Fixed missed credentials and wrong line numbers with mixed CR, CRLF and LF. All 24 tests passed. [Regression test](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py)

## 2026-12-27 — Unreleased

- Fixed missed first-line credentials in UTF-8 files with a BOM. All 23 tests passed. [Regression test](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py)

## 2026-12-26 — Unreleased

- Detect quoted credential assignments after shell `export`. All 22 tests passed. [Tests](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py)

## 2026-12-25 — Unreleased

- Count newlines between credential matches within each rule. All 21 tests passed. [Regression coverage](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py)

## 2026-12-24 — Unreleased

- Report the credential assignment line after blank lines in LF and CRLF files. [Regression tests](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) · 16 tests passed.
- Detect a payment card written with spaces right after a phone number on the same line.
- Keep scan time proportional to file size when one very long line holds many numbers.
- Add optional random-input tests with [Hypothesis](https://hypothesis.readthedocs.io/): `pip install hypothesis`, then run the test suite as usual.

## 2026-12-23 — v0.2.1

- Fix a crash on ID-like numbers written with full-width digits.
- Detect numbers that directly touch Korean, Chinese or Japanese text.
- Detect home folder paths with non-Latin user names.

## 2026-12-23 — v0.2.0

- Detect personal data: Korean, Chinese, Taiwanese, Japanese and US ID numbers, payment cards, Korean, Japanese and Chinese mobile numbers, and home folder paths.
- Install with pipx and run it as `release-scope`.
- Add `--emails` to report personal email addresses.

## 2026-12-23 — Initial release (v0.1.0)

- Scan the staged Git snapshot and output redacted findings.
- Added CLI, JSON reporting, tests and documentation in English, Korean, Japanese and Simplified Chinese.
- No external runtime dependencies.
