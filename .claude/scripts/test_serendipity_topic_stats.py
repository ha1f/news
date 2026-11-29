#!/usr/bin/env python3
"""serendipity_topic_stats.py のテスト (#718)。"""
import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import serendipity_topic_stats as sts  # noqa: E402

PAGE = '---\nlayout: profile\ntitle: "研究者"\nprofile: researcher\ntopics: [科学, AI, 社会]\n---\n'


def post(serendipity, tags):
    head = "---\nlayout: post\nprofile: researcher\n"
    if serendipity is not None:
        head += f"serendipity: [{', '.join(map(str, serendipity))}]\n"
    head += "article_tags:\n" + "".join(f"  - [{', '.join(t)}]\n" for t in tags) + "---\n\nリード。\n\n"
    body = "".join(f"{i}. [見出し{i}](https://example.com/{i}) (HN)<br>\n   読みどころ\n\n" for i in range(1, len(tags) + 1))
    return head + body


class PicksTest(unittest.TestCase):
    def test_picks_return_tags_and_title(self):
        text = post([2, 3], [["AI"], ["科学"], ["経済"]])
        self.assertEqual(sts.picks(text), [(2, ["科学"], "見出し2"), (3, ["経済"], "見出し3")])

    def test_no_serendipity(self):
        self.assertEqual(sts.picks(post(None, [["AI"]])), [])

    def test_out_of_range_number_is_skipped(self):
        self.assertEqual(sts.picks(post([5], [["AI"]])), [])


class SummarizeTest(unittest.TestCase):
    def test_counts_head_and_any_topic_separately(self):
        days = [("2026-11-01", [(9, ["科学"], "a"), (10, ["経済"], "b")]),
                ("2026-11-02", [(8, ["社会"], "c")]),
                ("2026-11-03", [(7, ["科学", "社会"], "d")])]
        s = sts.summarize(["科学", "AI", "社会"], days)
        self.assertEqual((s["days"], s["picks"], s["in_head"], s["head_days"], s["in_topics"]), (3, 4, 2, 2, 3))
        self.assertEqual([i[0] for i in s["head_items"]], ["2026-11-01", "2026-11-03"])
        self.assertEqual(s["per_topic"], {"科学": 2, "AI": 0, "社会": 2})

    def test_broken_article_tags_do_not_stop(self):
        text = "---\nserendipity: [1]\narticle_tags: [[AI]]\n---\n\n1. [a](https://e/1) (HN)\n"
        self.assertEqual(sts.picks(text), [])

    def test_empty_topics(self):
        s = sts.summarize([], [("2026-11-01", [(1, ["科学"], "a")])])
        self.assertEqual((s["head"], s["in_head"], s["in_topics"]), (None, 0, 0))


class MainTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        (root / "profiles").mkdir()
        (root / "_posts").mkdir()
        (root / "profiles" / "researcher.md").write_text(PAGE, encoding="utf-8")
        (root / "profiles" / "index.md").write_text("---\n---\n", encoding="utf-8")
        (root / "_posts" / "2026-11-04-news-researcher.md").write_text(post([1], [["科学"]]), encoding="utf-8")
        (root / "_posts" / "2026-11-05-news-researcher.md").write_text(post([1, 2], [["科学"], ["経済"]]), encoding="utf-8")
        # メインフィードの日次ページは数えない
        (root / "_posts" / "2026-11-05-news.md").write_text(post([1], [["科学"]]), encoding="utf-8")
        self.root = str(root)

    def tearDown(self):
        self.tmp.cleanup()

    def run_main(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = sts.main(["--root", self.root, *args])
        return code, out.getvalue()

    def test_since_filters_days(self):
        code, out = self.run_main("--since", "2026-11-05", "--list")
        self.assertEqual(code, 0)
        self.assertIn("日数 1 / 興味の外の枠 2 本 / 看板の先頭「科学」と重なる 1 本（1 日）", out)
        self.assertIn("2026-11-05 1本目 ['科学'] 見出し1", out)

    def test_until(self):
        _, out = self.run_main("--since", "2026-11-01", "--until", "2026-11-04")
        self.assertIn("日数 1 / 興味の外の枠 1 本", out)

    def test_unknown_profile(self):
        with contextlib.redirect_stderr(io.StringIO()):
            code, _ = self.run_main("--since", "2026-11-01", "--profile", "nobody")
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
