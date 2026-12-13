#!/usr/bin/env python3
"""check_protected_paths.py のユニットテスト"""
import unittest
from check_protected_paths import parse_guardrails, parse_stdin_files, protected_hits


class TestProtectedHits(unittest.TestCase):
    PATTERNS = [
        ".claude/skills/review-and-merge/**",
        ".github/workflows/**",
        ".claude/GUARDRAILS.md",
    ]

    def test_exact_match(self):
        self.assertEqual(
            protected_hits([".claude/GUARDRAILS.md"], self.PATTERNS),
            [".claude/GUARDRAILS.md"],
        )

    def test_prefix_match(self):
        self.assertEqual(
            protected_hits([".github/workflows/pages.yml"], self.PATTERNS),
            [".github/workflows/pages.yml"],
        )

    def test_nested_prefix_match(self):
        hits = protected_hits(
            [".claude/skills/review-and-merge/scripts/classify_prs.py"],
            self.PATTERNS,
        )
        self.assertEqual(
            hits,
            [".claude/skills/review-and-merge/scripts/classify_prs.py"],
        )

    def test_no_match(self):
        self.assertEqual(
            protected_hits(["about.md", "README.md"], self.PATTERNS),
            [],
        )

    def test_develop_issue_not_protected(self):
        self.assertEqual(
            protected_hits(
                [".claude/skills/develop-issue/SKILL.md"],
                self.PATTERNS,
            ),
            [],
        )

    def test_mixed(self):
        files = ["about.md", ".claude/GUARDRAILS.md", ".github/workflows/ci.yml"]
        hits = protected_hits(files, self.PATTERNS)
        self.assertEqual(hits, [".claude/GUARDRAILS.md", ".github/workflows/ci.yml"])

    def test_dir_itself_matches_prefix(self):
        hits = protected_hits([".github/workflows"], self.PATTERNS)
        self.assertEqual(hits, [".github/workflows"])


class TestParseGuardrails(unittest.TestCase):
    def test_parse_protected_paths(self):
        text = """```yaml
max_new_issues_per_day: 3
protected_paths:
  - .claude/skills/review-and-merge/**
  - .github/workflows/**
  - .claude/GUARDRAILS.md
```"""
        config = parse_guardrails(text)
        self.assertEqual(config["max_new_issues_per_day"], 3)
        self.assertEqual(len(config["protected_paths"]), 3)
        self.assertIn(".claude/GUARDRAILS.md", config["protected_paths"])




class TestHelp(unittest.TestCase):
    def test_stdin_accepts_json_and_lines(self):
        # gh api --jq '.[].filename' の改行区切りを渡して JSONDecodeError で落ちた（2026-12-13 review run）
        self.assertEqual(parse_stdin_files('["a.md", "b.md"]'), ["a.md", "b.md"])
        self.assertEqual(parse_stdin_files("a.md\nREADME.md\n\n"), ["a.md", "README.md"])
        self.assertEqual(parse_stdin_files(""), [])

    def test_help_does_not_wait_for_stdin(self):
        import subprocess
        import sys
        from pathlib import Path
        script = Path(__file__).with_name("check_protected_paths.py")
        # stdin を開いたまま渡し、--help が stdin を待たずに終わることを確かめる
        proc = subprocess.run(
            [sys.executable, str(script), "--help"],
            stdin=subprocess.PIPE, capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(proc.returncode, 0)
        self.assertIn("使い方", proc.stdout)


if __name__ == "__main__":
    unittest.main()
