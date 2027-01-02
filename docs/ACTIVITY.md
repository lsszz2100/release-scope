# Project activity

[English](ACTIVITY.md) · [한국어](ACTIVITY.ko.md) · [日本語](ACTIVITY.ja.md) · [简体中文](ACTIVITY.zh.md)

| Date (KST) | Activity | Validation |
|---|---|---|
| 2026-12-23 | Initial open-source release. Implemented staged snapshot inspection, redacted reporting and multilingual documentation. | Six local unit tests passed. |

- 2026-12-24 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) · Fixed credential line numbers after blank lines. 16 tests passed (LF, CRLF).

- 2026-12-25 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — Count newlines between credential matches within each rule. All 21 tests passed.

- 2026-12-26 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — Detect quoted credential assignments after shell `export`. All 22 tests passed.

- 2026-12-27 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — Fixed missed first-line credentials in UTF-8 files with a BOM. All 23 tests passed.

- 2026-12-28 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — Fixed missed credentials and wrong line numbers with mixed CR, CRLF and LF. All 24 tests passed.

- 2026-12-29 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — v0.3.0: added `--range A..B` / `A...B` and `--all` inspection modes, `--install-hook` / `--uninstall-hook` pre-commit hook, repository-relative paths from subdirectories. All 34 tests passed.

- 2026-12-31 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — Temporary Git repositories now ignore global Git settings during tests. A global hook previously broke nine tests. 31 passed, 3 skipped.

- 2027-01-01 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/release_scope.py) — Corrected the misleading “changed” label for full HEAD scans. unittest ✅ 31 · ⏭ 3 (Hypothesis)

- 2027-01-02 · [Release Scope](https://github.com/lsszz2100/release-scope/blob/main/tests/test_release_scope.py) — From a subdirectory, the default scan checks staged files across the repository. Paths start at the repository root. unittest ✅ 32 · ⏭ 3 (Hypothesis)
