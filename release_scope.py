"""Check the staged Git snapshot before a public release."""

import argparse
import json
import re
import subprocess
import sys
from pathlib import PurePosixPath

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


def inspect_staged(emails=False):
    changed = set(git("diff", "--cached", "--no-ext-diff", "--name-only", "-z", "--diff-filter=ACMRTU").split(b"\x00"))
    findings = []
    for entry in git("ls-files", "--stage", "-z").split(b"\x00"):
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
        size = int(git("cat-file", "-s", object_id))
        if size > MAX_BYTES:
            findings.append({"rule": "manual-binary-or-large-file-review", "path": path})
            continue
        findings.extend(inspect_blob(path, git("cat-file", "blob", object_id), emails=emails))
    return findings, len(changed - {b""})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Produce machine-readable results.")
    parser.add_argument("--emails", action="store_true", help="Also report personal email addresses.")
    args = parser.parse_args(argv)
    try:
        findings, count = inspect_staged(args.emails)
    except (subprocess.CalledProcessError, OSError, ValueError):
        print("Unable to inspect the staged Git snapshot.", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({"files": count, "findings": findings}, ensure_ascii=True))
    else:
        for finding in findings:
            location = finding["path"] + (f":{finding['line']}" if "line" in finding else "")
            print(f"{finding['rule']}: {location!r}")
        print(f"Checked {count} staged paths; {len(findings)} findings.")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
