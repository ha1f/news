#!/usr/bin/env python3
"""check_serendipity_topic.py のテスト (#718)。"""
import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_serendipity_topic as cst  # noqa: E402

PAGE = '---\nlayout: profile\ntitle: "研究者"\nprofile: researcher\ntopics: [科学, AI, 社会]\n---\n'


def post(serendipity, tags):
    head = "---\nlayout: post\nprofile: researcher\n"
    if serendipity is not None:
        head += f"serendipity: [{', '.join(map(str, serendipity))}]\n"
    head += "article_tags:\n" + "".join(f"  - [{', '.join(t)}]\n" for t in tags) + "---\n\nリード。\n\n"
    body = "".join(f"{i}. [見出し{i}](https://example.com/{i}) (HN)<br>\n   読みどころ\n\n" for i in range(1, len(tags) + 1))
    return head + body


class ViolationsTest(unittest.TestCase):
    def test_head_topic_in_serendipity_is_flagged(self):
        text = post([2, 3], [["AI"], ["科学", "社会"], ["経済"]])
        self.assertEqual(cst.violations(text, "科学"), [(2, "見出し2")])

    def test_second_topic_is_not_flagged(self):
        # 2語目以降（AI・社会）は数えない
        self.assertEqual(cst.violations(post([1, 2], [["AI"], ["社会"]]), "科学"), [])

    def test_head_topic_outside_serendipity_is_fine(self):
        self.assertEqual(cst.violations(post([2], [["科学"], ["経済"]]), "科学"), [])

    def test_no_head(self):
        self.assertEqual(cst.violations(post([1], [["科学"]]), None), [])


class MainTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "profiles").mkdir()
        (self.root / "_posts").mkdir()
        (self.root / "profiles" / "researcher.md").write_text(PAGE, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_main(self, *names):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = cst.main([str(self.root / "_posts" / n) for n in names], root=self.root)
        return rc, out.getvalue()

    def write(self, name, text):
        (self.root / "_posts" / name).write_text(text, encoding="utf-8")

    def test_ng_exits_1(self):
        self.write("2026-12-06-news-researcher.md", post([2], [["AI"], ["科学"]]))
        rc, out = self.run_main("2026-12-06-news-researcher.md")
        self.assertEqual(rc, 1)
        self.assertIn("NG", out)
        self.assertIn("2本目", out)
        self.assertIn("「科学」", out)

    def test_ok_exits_0(self):
        self.write("2026-12-06-news-researcher.md", post([1], [["経済"], ["科学"]]))
        rc, out = self.run_main("2026-12-06-news-researcher.md")
        self.assertEqual(rc, 0)
        self.assertNotIn("NG", out)

    def test_main_feed_is_skipped(self):
        self.write("2026-12-06-news.md", post([1], [["科学"]]))
        rc, _ = self.run_main("2026-12-06-news.md")
        self.assertEqual(rc, 0)

    def test_missing_page_warns_without_failing(self):
        self.write("2026-12-06-news-designer.md", post([1], [["デザイン"]]))
        rc, out = self.run_main("2026-12-06-news-designer.md")
        self.assertEqual(rc, 0)
        self.assertIn("WARN", out)

    def test_missing_post_exits_2(self):
        with contextlib.redirect_stderr(io.StringIO()):
            rc, _ = self.run_main("2026-12-06-news-researcher.md")
        self.assertEqual(rc, 2)

    def test_no_args(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cst.main([], root=self.root), 2)


if __name__ == "__main__":
    unittest.main()
