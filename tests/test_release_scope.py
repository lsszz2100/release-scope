import contextlib
import io
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from release_scope import (
    BACKUP_SUFFIX,
    HOOK_MARKER,
    inspect_all,
    inspect_blob,
    inspect_range,
    inspect_staged,
    main,
    parse_range,
    path_rule,
)

TOKEN = b"gh" + b"p_" + b"A" * 36


def stage_file(name, content):
    target = Path(name)
    target.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes):
        target.write_bytes(content)
    else:
        target.write_text(content, encoding="utf-8")
    subprocess.run(["git", "add", name], check=True)


def commit(message):
    subprocess.run(["git", "commit", "-q", "-m", message], check=True)


class ReleaseScopeTests(unittest.TestCase):
    def test_mixed_line_endings(self):
        assignment = b'password="' + b"x" * 12 + b'"'
        data = b"header\r" + assignment + b"\r\n\n" + assignment
        self.assertEqual(inspect_blob("config", data), [
            {"rule": "literal-credential", "path": "config", "line": n}
            for n in (2, 4)
        ])

    def test_utf8_bom_only_at_start(self):
        bom = b"\xef\xbb\xbf"
        assignment = b'password="' + b"x" * 12 + b'"'
        self.assertEqual(inspect_blob("config", bom + assignment), [
            {"rule": "literal-credential", "path": "config", "line": 1}
        ])
        self.assertEqual(inspect_blob("config", b"prefix" + bom + assignment), [])

    def test_shell_export(self):
        value = b"x" * 12
        data = b'export API_KEY="placeholder"\r\n  export\tAPI_KEY="' + value + b'"'
        self.assertEqual(inspect_blob("sample.sh", data), [
            {"rule": "literal-credential", "path": "sample.sh", "line": 2}
        ])
        self.assertEqual(inspect_blob("sample.sh", b"exported API_KEY='" + value + b"'"), [])

    def test_credentials_without_echo(self):
        token = b"gh" + b"p_" + b"a" * 36
        findings = inspect_blob("app.py", b"first\n" + token)
        self.assertEqual(findings, [{"rule": "github-token", "path": "app.py", "line": 2}])
        self.assertNotIn(token.decode(), repr(findings))

    def test_line_counts_restart_per_rule(self):
        marker = b"-----BEGIN " + b"PRIVATE KEY-----"
        assignment = b'password = "' + b"x" * 12 + b'"'
        data = b"\r\n".join([
            assignment, assignment.replace(b"x" * 12, b"placeholder"), assignment,
            marker + b" " + marker, b"", marker,
        ])
        findings = inspect_blob("sample", data)
        self.assertEqual([(f["rule"], f["line"]) for f in findings], [
            ("private-key", 4), ("private-key", 4), ("private-key", 6),
            ("literal-credential", 1), ("literal-credential", 3),
        ])

    def test_literal_line_after_blank_lines(self):
        for newline in (b"\n", b"\r\n"):
            with self.subTest(newline=newline):
                data = newline.join([b"header", b"", b"  ", b'\tpassword = "' + b"x" * 12 + b'"'])
                self.assertEqual(inspect_blob("config", data), [
                    {"rule": "literal-credential", "path": "config", "line": 4}
                ])

    def test_environment_template(self):
        self.assertIsNone(path_rule(".env.example"))
        self.assertEqual(path_rule("app/.env.production"), "environment-file")
        self.assertEqual(inspect_blob(".env.example", b'API_KEY="your_placeholder"'), [])

    def test_private_key(self):
        self.assertEqual(inspect_blob("notes.txt", b"-----BEGIN " + b"PRIVATE KEY-----")[0]["rule"], "private-key")

    def test_sensitive_file(self):
        self.assertEqual(path_rule("runtime/session.sqlite"), "sensitive-file")

    def test_binary_review(self):
        self.assertEqual(inspect_blob("image.bin", b"\x00")[0]["rule"], "manual-binary-or-large-file-review")

    def test_staged_content_not_working_copy(self):
        previous = Path.cwd()
        with tempfile.TemporaryDirectory() as directory:
            try:
                os.chdir(directory)
                subprocess.run(["git", "init", "-q"], check=True)
                file = Path("app.txt")
                file.write_text("safe")
                subprocess.run(["git", "add", "app.txt"], check=True)
                file.write_bytes(b"gh" + b"p_" + b"A" * 36)
                self.assertEqual(inspect_staged(), ([], 1))
                subprocess.run(["git", "add", "app.txt"], check=True)
                file.write_text("safe")
                self.assertEqual(inspect_staged()[0][0]["rule"], "github-token")
            finally:
                os.chdir(previous)


class RepositoryTestCase(unittest.TestCase):
    """Run each test inside a fresh temporary Git repository."""

    def setUp(self):
        # Keep user hooks and signing preferences out of disposable repositories.
        config = patch.dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull)
        config.start()
        self.addCleanup(config.stop)
        self.previous = Path.cwd()
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.addCleanup(os.chdir, self.previous)
        os.chdir(self.temp.name)
        subprocess.run(["git", "init", "-q"], check=True)
        subprocess.run(["git", "config", "user.email", "tester@example.invalid"], check=True)
        subprocess.run(["git", "config", "user.name", "Tester"], check=True)

    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(list(argv))
        return code, out.getvalue(), err.getvalue()


class RangeAndAllTests(RepositoryTestCase):
    def test_staged_from_subdirectory_includes_siblings(self):
        stage_file("app/readme.txt", "hello")
        stage_file("other/example.txt", TOKEN)
        os.chdir("app")
        self.assertEqual(inspect_staged(), (
            [{"rule": "github-token", "path": "other/example.txt", "line": 1}], 2,
        ))

    def test_range_reports_changes_between_commits(self):
        stage_file("README.md", "hello\n")
        commit("init")
        stage_file("app.txt", b"first\n" + TOKEN)
        commit("add token")
        stage_file("README.md", "hello again\n")
        commit("edit readme")
        self.assertEqual(inspect_range("HEAD~2..HEAD"), (
            [{"rule": "github-token", "path": "app.txt", "line": 2}], 2,
        ))
        self.assertEqual(inspect_range("HEAD~1..HEAD"), ([], 1))
        # A staged secret is outside the commit range and must not be reported.
        stage_file("staged.txt", TOKEN)
        self.assertEqual(inspect_range("HEAD~1..HEAD"), ([], 1))

    def test_range_three_dots_uses_the_merge_base(self):
        stage_file("README.md", "hello\n")
        commit("init")
        base = subprocess.run(
            ["git", "branch", "--show-current"], capture_output=True, text=True, check=True
        ).stdout.strip()
        subprocess.run(["git", "checkout", "-q", "-b", "feature"], check=True)
        stage_file("feature.txt", "safe feature\n")
        commit("feature work")
        subprocess.run(["git", "checkout", "-q", base], check=True)
        stage_file("README.md", "hello again\n")
        stage_file("other.txt", TOKEN)
        commit("main moves on")
        self.assertEqual(inspect_range(base + "...feature"), ([], 1))
        # Two dots compare the two tips, so the base-side README edit shows up reversed.
        self.assertEqual(inspect_range(base + "..feature"), ([], 2))

    def test_range_must_be_two_commits(self):
        for spec in ("HEAD", "..HEAD", "HEAD..", "A..B C"):
            with self.subTest(spec=spec):
                with self.assertRaises(ValueError):
                    parse_range(spec)
        stage_file("README.md", "hello\n")
        commit("init")
        code, _, err = self.run_main("--range", "HEAD")
        self.assertEqual(code, 2)
        self.assertIn("commit range", err)
        code, _, err = self.run_main("--range", "HEAD..does-not-exist")
        self.assertEqual(code, 2)
        self.assertIn("Unable to inspect", err)

    def test_all_reports_every_tracked_file_in_head(self):
        stage_file("app.txt", TOKEN)
        commit("add token")
        stage_file("README.md", "hello\n")
        commit("edit readme")
        self.assertEqual(inspect_staged(), ([], 0))
        self.assertEqual(inspect_all(), (
            [{"rule": "github-token", "path": "app.txt", "line": 1}], 2,
        ))
        stage_file("untracked.txt", TOKEN)  # staged, not committed -> not in HEAD
        self.assertEqual(inspect_all()[0], [{"rule": "github-token", "path": "app.txt", "line": 1}])

    def test_cli_output_for_range_and_all(self):
        stage_file("app.txt", TOKEN)
        commit("add token")
        stage_file("README.md", "hello\n")
        commit("edit readme")
        code, out, _ = self.run_main("--range", "HEAD~1..HEAD", "--json")
        self.assertEqual(code, 0)
        self.assertIn('"files": 1', out)
        code, out, _ = self.run_main("--all", "--json")
        self.assertEqual(code, 1)
        self.assertIn('"rule": "github-token"', out)
        code, out, _ = self.run_main("--all")
        self.assertEqual(code, 1)
        self.assertIn("Checked 2 tracked paths in HEAD; 1 finding.", out)
        self.assertNotIn(TOKEN.decode(), out)
        for args, expected in [
            ([], "Checked 0 staged paths; 0 findings."),
            (["--range", "HEAD~1..HEAD"], "Checked 1 changed path; 0 findings."),
        ]:
            with self.subTest(args=args):
                code, out, _ = self.run_main(*args)
                self.assertEqual(code, 0)
                self.assertEqual(out.strip(), expected)

    def test_subdirectory_uses_repository_relative_paths(self):
        stage_file("README.md", "hello\n")
        commit("init")
        stage_file("sub/s.txt", b"line1\n" + TOKEN)
        commit("add sub token")
        os.chdir("sub")
        self.assertEqual(inspect_range("HEAD~1..HEAD"), (
            [{"rule": "github-token", "path": "sub/s.txt", "line": 2}], 1,
        ))
        stage_file("c.txt", TOKEN)
        self.assertEqual(inspect_staged(), (
            [{"rule": "github-token", "path": "sub/c.txt", "line": 1}], 1,
        ))


class HookTests(RepositoryTestCase):
    def hook_file(self):
        return Path(".git/hooks/pre-commit")

    def write_foreign_hook(self):
        hook = self.hook_file()
        hook.parent.mkdir(parents=True, exist_ok=True)
        hook.write_text("#!/bin/sh\necho foreign hook\n", encoding="utf-8")
        hook.chmod(0o755)
        return hook

    def test_install_hook_creates_executable_script(self):
        code, out, _ = self.run_main("--install-hook")
        self.assertEqual(code, 0)
        hook = self.hook_file()
        self.assertTrue(hook.exists())
        content = hook.read_text(encoding="utf-8")
        self.assertIn(HOOK_MARKER, content)
        self.assertIn("release-scope", content)
        self.assertTrue(os.access(hook, os.X_OK))
        # Installing again over our own hook is idempotent.
        code, _, _ = self.run_main("--install-hook")
        self.assertEqual(code, 0)

    def test_foreign_hook_is_kept_unless_forced(self):
        hook = self.write_foreign_hook()
        code, out, _ = self.run_main("--install-hook")
        self.assertEqual(code, 2)
        self.assertIn("--force", out)
        self.assertIn("foreign hook", hook.read_text(encoding="utf-8"))
        code, out, _ = self.run_main("--install-hook", "--force")
        self.assertEqual(code, 0)
        self.assertIn(HOOK_MARKER, hook.read_text(encoding="utf-8"))
        backup = hook.with_name(hook.name + BACKUP_SUFFIX)
        self.assertIn("foreign hook", backup.read_text(encoding="utf-8"))
        self.assertIn(str(backup), out)
        # Replacing another foreign hook while the backup already exists is refused.
        self.write_foreign_hook()
        code, out, _ = self.run_main("--install-hook", "--force")
        self.assertEqual(code, 2)
        self.assertIn("already exists", out)
        self.assertIn("foreign hook", backup.read_text(encoding="utf-8"))

    def test_uninstall_hook_removes_only_our_hook(self):
        self.write_foreign_hook()
        code, out, _ = self.run_main("--uninstall-hook")
        self.assertEqual(code, 2)
        self.assertTrue(self.hook_file().exists())
        self.hook_file().unlink()
        self.run_main("--install-hook")
        code, out, _ = self.run_main("--uninstall-hook")
        self.assertEqual(code, 0)
        self.assertFalse(self.hook_file().exists())
        code, out, _ = self.run_main("--uninstall-hook")
        self.assertEqual(code, 0)
        self.assertIn("No pre-commit hook", out)

    def test_hook_outside_a_repository(self):
        with tempfile.TemporaryDirectory() as directory:
            os.chdir(directory)
            code, _, err = self.run_main("--install-hook")
            self.assertEqual(code, 2)
            self.assertIn("hooks", err)
            code, _, err = self.run_main("--uninstall-hook")
            self.assertEqual(code, 2)
            self.assertIn("hooks", err)


if __name__ == "__main__":
    unittest.main()
