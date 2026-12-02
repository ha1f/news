#!/usr/bin/env python3
"""check_lead_paywall.py のテスト (#731)。

要点は2つ: 先頭3本の会員限定が2本以上なら落ちること、`一部会員限定` や4本目
以降の会員限定では落ちないこと。数え方を取り違えると、研究者フィードの Nature・
Science（一部会員限定）まで後ろに回させてしまう。
"""
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import check_lead_paywall as c

FRONT = ('---\nlayout: post\ntitle: "見出し"\ndate: 2026-12-02\n'
         'article_tags:\n  - [ビジネス, 経済]\n  - [ビジネス]\n  - [AI]\n  - [開発]\n---\n\nリード。\n\n')


def item(n, label):
    return f"{n}. [見出し{n}](https://example.com/{n}) ({label})<br>\n   読みどころ{n}。\n\n"


def post(labels):
    d = Path(tempfile.mkdtemp())
    p = d / "2026-12-02-news.md"
    p.write_text(FRONT + "".join(item(i + 1, l) for i, l in enumerate(labels)), encoding="utf-8")
    return p


def run(argv):
    out = io.StringIO()
    with redirect_stdout(out):
        rc = c.main(argv)
    return rc, out.getvalue()


class TestIsPaywalled(unittest.TestCase):
    def test_labels(self):
        self.assertTrue(c.is_paywalled("日経・会員限定"))
        self.assertTrue(c.is_paywalled("はてブ・会員限定"))
        self.assertTrue(c.is_paywalled("FT・英語/会員限定"))
        self.assertFalse(c.is_paywalled("Nature・英語/一部会員限定"))
        self.assertFalse(c.is_paywalled("Science・英語/一部会員限定"))
        self.assertFalse(c.is_paywalled("TechCrunch・英語"))
        self.assertFalse(c.is_paywalled("Publickey"))
        self.assertFalse(c.is_paywalled(None))


class TestMain(unittest.TestCase):
    def test_two_in_lead_fails(self):
        """2026-12-02 のメインと同じ形（1・2本目が日経）"""
        p = post(["日経・会員限定", "日経・会員限定", "TechCrunch・英語", "Publickey"])
        rc, out = run([str(p)])
        self.assertEqual(rc, 1)
        self.assertIn("1, 2本目", out)

    def test_three_in_lead_fails(self):
        p = post(["日経・会員限定", "はてブ・会員限定", "日経・会員限定", "Publickey"])
        rc, out = run([str(p)])
        self.assertEqual(rc, 1)
        self.assertIn("1, 2, 3本目", out)

    def test_one_in_lead_passes(self):
        """いちばん大きいニュースが会員限定なら1本目に置いてよい"""
        p = post(["日経・会員限定", "TechCrunch・英語", "Publickey", "日経・会員限定", "日経・会員限定"])
        rc, out = run([str(p)])
        self.assertEqual(rc, 0)
        self.assertNotIn("NG", out)
        self.assertIn("先頭3本の会員限定 1/3 枠", out)
        self.assertIn("全体 3/5 本", out)

    def test_partial_paywall_not_counted(self):
        p = post(["Nature・英語/一部会員限定", "Science・英語/一部会員限定", "日経・会員限定"])
        rc, _ = run([str(p)])
        self.assertEqual(rc, 0)

    def test_summary_does_not_fail(self):
        p = post(["日経・会員限定", "日経・会員限定", "Publickey"])
        rc, out = run(["--summary", str(p)])
        self.assertEqual(rc, 0)
        self.assertNotIn("NG", out)
        self.assertIn("先頭3本の会員限定 2/3 枠", out)

    def test_lead_topics(self):
        """先頭3行だけを見る（4行目の 開発 は数えない）"""
        p = post(["日経・会員限定", "Publickey", "Publickey", "Publickey"])
        self.assertEqual(c.lead_topics(p), {"ビジネス", "経済", "AI"})
        _, out = run([str(p)])
        self.assertIn("トピック 平均 3.00 種", out)

    def test_unknown_option_rejected(self):
        """--sumary のような打ち間違いで検査モードに落ちない"""
        p = post(["Publickey"])
        rc, _ = run(["--sumary", str(p)])
        self.assertEqual(rc, 2)

    def test_missing_file_fails(self):
        rc, out = run(["/nonexistent/2026-12-02-news.md"])
        self.assertEqual(rc, 1)
        self.assertIn("ファイルがありません", out)


if __name__ == "__main__":
    unittest.main()
