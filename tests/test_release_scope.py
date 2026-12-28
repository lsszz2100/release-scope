import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from release_scope import inspect_blob, path_rule, inspect_staged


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


if __name__ == "__main__":
    unittest.main()
