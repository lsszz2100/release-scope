<div align="center">

# Release Scope

**Know what is staged before you publish it.**

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-15803D)](LICENSE)
[![Latest release](https://img.shields.io/github/v/release/lsszz2100/release-scope)](https://github.com/lsszz2100/release-scope/releases)
[![CI](https://github.com/lsszz2100/release-scope/actions/workflows/ci.yml/badge.svg)](https://github.com/lsszz2100/release-scope/actions/workflows/ci.yml)
[![GitHub stars](https://img.shields.io/github/stars/lsszz2100/release-scope?style=social)](https://github.com/lsszz2100/release-scope/stargazers)

[English](README.md) · [한국어](docs/README.ko.md) · [日本語](docs/README.ja.md) · [简体中文](docs/README.zh.md)

</div>

A clean working tree does not prove that the staged version is safe to publish. Release Scope inspects the exact staged Git objects and reports suspicious paths, recognizable credential patterns, and files that need manual review. It also finds personal data such as national IDs, card numbers and phone numbers. It never displays a matched value.

## Quick start

Run inside a Git worktree with staged changes.

```sh
pipx install git+https://github.com/lsszz2100/release-scope
git add README.md
release-scope
```

Use `--json` for structured results.

```json
{
  "files": 1,
  "findings": [
    {"rule": "environment-file", "path": ".env"}
  ]
}
```

| Exit code | Meaning |
| --- | --- |
| 0 | No findings in the inspected staged paths |
| 1 | Review required |
| 2 | Inspection failed |

## What to inspect

| Command | Scope |
| --- | --- |
| `release-scope` | The staged snapshot — what your next commit would publish |
| `release-scope --range origin/main..HEAD` | Files changed in a commit range, read from the tree at the end commit — the branch or pull request you are about to merge |
| `release-scope --all` | Every file tracked in `HEAD` — run it once before making a private repository public |

`--range` takes `A..B` (compare the two tips) or `A...B` (compare from the merge base).
Deleted paths are skipped in every mode; added, copied, modified, renamed and type-changed
paths are inspected.

### Pre-commit hook

```sh
release-scope --install-hook      # writes .git/hooks/pre-commit and marks it executable
release-scope --uninstall-hook    # removes only the hook it installed
```

The hook runs `release-scope` on the staged snapshot and blocks the commit (exit 1) when it
finds something. A `pre-commit` hook that release-scope did not write is left untouched and
the command exits 2; add `--force` to keep it as `pre-commit.pre-release-scope` and install
the release-scope hook in its place.

## Personal data

Keys are not the only thing that gets published by accident. Staged text is also checked for:

| Kind | Coverage | How false alarms are reduced |
| --- | --- | --- |
| National IDs | Korea, China, Taiwan, Japan (My Number), US (SSN) | check digit or real birth date; My Number and SSN also need a keyword on the line |
| Payment cards | 16-digit cards and Amex | Luhn check; published test cards are skipped |
| Mobile numbers | Korea, Japan, China | common dummy numbers are skipped; Chinese numbers need a keyword |
| Home folder paths | `/home/<name>`, `/Users/<name>`, `C:\Users\<name>` | generic names such as `user` and `runner` are skipped |
| Email addresses | only with `--emails` | role, example and noreply addresses are skipped |

Names, street addresses and landline numbers are not detected.

## How it works

```mermaid
flowchart LR
    A[Git index] --> B[Staged blob]
    B --> C[Path and content checks]
    C --> D[Redacted findings]
    D --> E[Review before release]
```


1. Enumerates added, copied, modified, renamed and type-changed index paths.
2. Reads their staged objects by object ID.
3. Checks common key formats, personal data and sensitive filenames; flags binary, oversized and nonregular files.
4. Emits rule names, paths and line numbers. Matched values are omitted.

This is a lightweight supplementary check. It can miss secrets and personal information and may flag legitimate examples. Review all changes, check dependencies and scan history with a dedicated scanner before publishing. No guarantee of security is made.

## Development

```sh
python -m unittest discover -s tests -v
```

[Release history](CHANGELOG.md) · [Project activity](docs/ACTIVITY.md) · [Security policy](SECURITY.md)

[Release Ready Kit · Try the Git staging lab](docs/kit.md)

## Check a staged line number (main)

```sh
pipx install git+https://github.com/lsszz2100/release-scope@main
mkdir scope-demo && cd scope-demo && git init -q
printf 'header\n\n  password = "%s"\n' synthetic > sample.txt
git add sample.txt
release-scope --json
```

`literal-credential` → `sample.txt` · `"line": 3` · `exit 1`

To test multiple matches, append the same line and stage the file again. Expect lines 3 and 4.

```sh
last=$(tail -n 1 sample.txt)
echo "$last" >> sample.txt
git add sample.txt
release-scope --json
```

### Shell · `export`

In a disposable repository, run the latest main build. Expect one finding on line 1 and exit code 1.

```sh
printf 'export API_KEY="%012d"\n' 0 > sample.sh
git add sample.sh
release-scope --json
```

### UTF-8 BOM · main

Run this in a disposable Git repository with the CLI installed from main. Expect one finding on line 1 and exit code 1.

```sh
printf '\357\273\277password="%012d"\n' 0 > sample.ini
git add sample.ini
release-scope --json
```

### CR / CRLF / LF · main

Install from main with `python3 -m pip install .` in a virtual environment. In an empty Git repository, expect lines 2 and 4 and exit code 1.

```sh
printf 'header\rpassword="%012d"\r\n\npassword="%012d"\n' 0 0 > sample.ini
git add sample.ini
release-scope --json
```

Temporary Git repositories now ignore global Git settings during tests. A global hook previously broke nine tests.

```sh
python3 -m unittest discover -s tests
```

## Git index / HEAD

In a checkout with nothing staged, the first command checks zero paths. The second still checks every tracked path in HEAD.

~~~sh
python3 release_scope.py
python3 release_scope.py --all
~~~

### Staged files (main)

From a subdirectory, the default scan checks staged files across the repository. Paths start at the repository root.

```sh
python3 "$(git rev-parse --show-toplevel)/release_scope.py"
```

⭐ If Release Scope keeps something out of your release, [star the repository](https://github.com/lsszz2100/release-scope/stargazers) — issues and ideas are welcome.
