"""Check the staged Git snapshot before a public release."""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

from personal_data import find_personal_data

RULES = {
    "private-key": re.compile(rb"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----"),
    "github-token": re.compile(rb"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b"),
    "aws-access-key": re.compile(rb"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    "google-api-key": re.compile(rb"\bAIza[A-Za-z0-9_-]{35}\b"),
    "slack-token": re.compile(rb"\bxox[baprs]-[A-Za-z0-9-]{12,}\b"),
    "literal-credential": re.compile(
        rb'''(?im)^[^\S\n]*(?:export[ \t]+)?["']?(?:api[_-]?key|access[_-]?token|client[_-]?secret|password|secret[_-]?key)["']?\s*[=:]\s*["'][^"'\r\n]{8,}["']'''
    ),
}
SENSITIVE_FILENAMES = {
    ".netrc", ".npmrc", ".pypirc", "credentials.json", "secrets.json",
    "id_rsa", "id_ed25519", "authorized_keys", "cookies.json",
}
SENSITIVE_SUFFIXES = {".pem", ".key", ".p12", ".pfx", ".sqlite", ".sqlite3", ".db"}
MAX_BYTES = 2 * 1024 * 1024


def git(*arguments):
    return subprocess.run(["git", *arguments], capture_output=True, check=True).stdout


def path_rule(path):
    name = PurePosixPath(path).name.lower()
    if name == ".env" or (name.startswith(".env.") and name not in {".env.example", ".env.sample", ".env.template"}):
        return "environment-file"
    if name in SENSITIVE_FILENAMES or PurePosixPath(name).suffix in SENSITIVE_SUFFIXES:
        return "sensitive-file"
    return None


def inspect_blob(path, content, size_limit=MAX_BYTES, emails=False):
    findings = []
    if rule := path_rule(path):
        findings.append({"rule": rule, "path": path})
    if len(content) > size_limit or b"\x00" in content:
        findings.append({"rule": "manual-binary-or-large-file-review", "path": path})
        return findings
    credential_content = content.removeprefix(b"\xef\xbb\xbf")
    if b"\r" in credential_content:
        credential_content = credential_content.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    for name, expression in RULES.items():
        line, offset = 1, 0
        for match in expression.finditer(credential_content):
            if name == "literal-credential" and re.search(
                rb"(?i)(?:example|placeholder|change_me|your[_-]|dummy|<[^>]+>)", match.group()
            ):
                continue
            line += credential_content.count(b"\n", offset, match.start())
            offset = match.start()
            findings.append({"rule": name, "path": path, "line": line})
    for line, rule in find_personal_data(content.decode("utf-8", errors="replace"), emails):
        findings.append({"rule": rule, "path": path, "line": line})
    return findings


def _inspect_object(path, object_id, emails=False):
    size = int(git("cat-file", "-s", object_id))
    if size > MAX_BYTES:
        return [{"rule": "manual-binary-or-large-file-review", "path": path}]
    return inspect_blob(path, git("cat-file", "blob", object_id), emails=emails)


def inspect_staged(emails=False):
    changed = set(git("diff", "--cached", "--no-ext-diff", "--name-only", "-z", "--diff-filter=ACMRTU").split(b"\x00"))
    findings = []
    for entry in git("ls-files", "--stage", "--full-name", "-z", "--", ":/").split(b"\x00"):
        if not entry:
            continue
        meta, path_bytes = entry.split(b"\t", 1)
        if path_bytes not in changed:
            continue
        mode, object_id, stage = meta.decode("ascii").split()
        path = path_bytes.decode("utf-8", errors="replace")
        if stage != "0" or mode not in {"100644", "100755"}:
            findings.append({"rule": "manual-nonregular-file-review", "path": path})
            continue
        findings.extend(_inspect_object(path, object_id, emails))
    return findings, len(changed - {b""})


def parse_range(spec):
    """Split "A..B" or "A...B" into (left, right, separator)."""
    for separator in ("...", ".."):
        if separator in spec:
            left, right = (part.strip() for part in spec.split(separator, 1))
            if left and right and not any(char.isspace() for char in left + right):
                return left, right, separator
    raise ValueError("a commit range must look like A..B or A...B")


def _inspect_tree(entries, changed, emails=False):
    findings = []
    for entry in entries:
        if not entry:
            continue
        meta, path_bytes = entry.split(b"\t", 1)
        if path_bytes not in changed:
            continue
        mode, kind, object_id = meta.decode("ascii").split()
        path = path_bytes.decode("utf-8", errors="replace")
        if kind != "blob" or mode not in {"100644", "100755"}:
            findings.append({"rule": "manual-nonregular-file-review", "path": path})
            continue
        findings.extend(_inspect_object(path, object_id, emails))
    return findings


def inspect_range(spec, emails=False):
    left, right, separator = parse_range(spec)
    changed = set(git("diff", "--no-ext-diff", "--name-only", "-z", "--diff-filter=ACMRTU", left + separator + right).split(b"\x00"))
    entries = git("ls-tree", "-r", "-z", "--full-tree", right).split(b"\x00")
    return _inspect_tree(entries, changed, emails), len(changed - {b""})


def inspect_all(emails=False):
    entries = [entry for entry in git("ls-tree", "-r", "-z", "--full-tree", "HEAD").split(b"\x00") if entry]
    changed = {entry.split(b"\t", 1)[1] for entry in entries}
    return _inspect_tree(entries, changed, emails), len(changed)


HOOK_MARKER = "# release-scope pre-commit hook"
HOOK_TEMPLATE = """#!/bin/sh
# release-scope pre-commit hook
# Installed by `release-scope --install-hook`; remove with `release-scope --uninstall-hook`.
if ! command -v release-scope >/dev/null 2>&1; then
  echo "release-scope is not on PATH; the pre-commit check cannot run." >&2
  echo "Install it with: pipx install git+https://github.com/lsszz2100/release-scope" >&2
  exit 1
fi
release-scope
"""
BACKUP_SUFFIX = ".pre-release-scope"


def hook_path():
    return Path(git("rev-parse", "--git-path", "hooks/pre-commit").decode("utf-8").strip())


def install_hook(force=False):
    target = hook_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    backup = None
    if target.exists():
        text = target.read_text(encoding="utf-8", errors="replace")
        if HOOK_MARKER not in text:
            if not force:
                return 2, (
                    "A pre-commit hook already exists at %s. Rerun with --force to keep it as %s."
                    % (target, target.name + BACKUP_SUFFIX)
                )
            backup = target.with_name(target.name + BACKUP_SUFFIX)
            if backup.exists():
                return 2, "Backup %s already exists; move it before running --install-hook --force." % backup
            target.rename(backup)
    target.write_text(HOOK_TEMPLATE, encoding="utf-8")
    target.chmod(0o755)
    message = "Installed pre-commit hook at %s." % target
    if backup is not None:
        message += " The previous hook is kept at %s." % backup
    return 0, message


def uninstall_hook():
    target = hook_path()
    if not target.exists():
        return 0, "No pre-commit hook at %s." % target
    text = target.read_text(encoding="utf-8", errors="replace")
    if HOOK_MARKER not in text:
        return 2, "The pre-commit hook at %s was not installed by release-scope; leaving it untouched." % target
    target.unlink()
    message = "Removed the release-scope pre-commit hook at %s." % target
    backup = target.with_name(target.name + BACKUP_SUFFIX)
    if backup.exists():
        message += " A previous hook is kept at %s." % backup
    return 0, message


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Produce machine-readable results.")
    parser.add_argument("--emails", action="store_true", help="Also report personal email addresses.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--range", dest="range_spec", metavar="A..B", help="Inspect files changed in a commit range, e.g. origin/main..HEAD.")
    mode.add_argument("--all", action="store_true", help="Inspect every file tracked in HEAD.")
    mode.add_argument("--install-hook", action="store_true", help="Install a pre-commit hook that runs release-scope on staged changes.")
    mode.add_argument("--uninstall-hook", action="store_true", help="Remove the pre-commit hook installed by --install-hook.")
    parser.add_argument("--force", action="store_true", help="With --install-hook: replace an existing pre-commit hook, keeping it as pre-commit.pre-release-scope.")
    args = parser.parse_args(argv)
    try:
        if args.install_hook:
            code, message = install_hook(args.force)
            print(message)
            return code
        if args.uninstall_hook:
            code, message = uninstall_hook()
            print(message)
            return code
        if args.range_spec is not None:
            findings, count = inspect_range(args.range_spec, args.emails)
        elif args.all:
            findings, count = inspect_all(args.emails)
        else:
            findings, count = inspect_staged(args.emails)
    except ValueError as error:
        print("Unable to inspect: %s" % error, file=sys.stderr)
        return 2
    except (subprocess.CalledProcessError, OSError):
        if args.install_hook or args.uninstall_hook:
            print("Unable to locate this repository's Git hooks.", file=sys.stderr)
        else:
            print("Unable to inspect the requested Git snapshot.", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({"files": count, "findings": findings}, ensure_ascii=True))
    else:
        for finding in findings:
            location = finding["path"] + (f":{finding['line']}" if "line" in finding else "")
            print(f"{finding['rule']}: {location!r}")
        scope = "changed" if args.range_spec is not None else "staged"
        if args.all:
            scope = "tracked"
        paths = "path" if count == 1 else "paths"
        snapshot = " in HEAD" if args.all else ""
        results = "finding" if len(findings) == 1 else "findings"
        print(f"Checked {count} {scope} {paths}{snapshot}; {len(findings)} {results}.")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
