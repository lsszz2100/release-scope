# Release Scope

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB)](https://www.python.org/) [![License: MIT](https://img.shields.io/badge/license-MIT-15803D)](LICENSE)

**A small, dependency-free pre-publish check for Git changes.**

[English](README.md) · [한국어](docs/README.ko.md) · [日本語](docs/README.ja.md) · [简体中文](docs/README.zh.md)

A clean working tree does not prove that the staged version is safe to publish. Release Scope inspects the exact staged Git objects and reports suspicious paths, recognizable credential patterns, and files that need manual review. It never displays a matched credential.

## Quick start

Run inside a Git worktree with staged changes.

```sh
git add README.md
python /path/to/release-scope/release_scope.py
```

Use `--json` for structured results.

| Exit code | Meaning |
| --- | --- |
| 0 | No findings in the inspected staged paths |
| 1 | Review required |
| 2 | Inspection failed |

## How it works

1. Enumerates added, copied, modified, renamed and type-changed index paths.
2. Reads their staged objects by object ID.
3. Checks common key formats and sensitive filenames; flags binary, oversized and nonregular files.
4. Emits rule names, paths and line numbers. Credential values are omitted.

This is a lightweight supplementary check. It can miss secrets and personal information and may flag legitimate examples. Review all changes, check dependencies and scan history with a dedicated scanner before publishing. No guarantee of security is made.

## Development

```sh
python -m unittest discover -s tests -v
```

[Release history](CHANGELOG.md) · [Project activity](docs/ACTIVITY.md) · [Security policy](SECURITY.md)
