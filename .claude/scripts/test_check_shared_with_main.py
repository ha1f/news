#!/usr/bin/env python3
"""check_shared_with_main の検証 (#742)。"""
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import check_shared_with_main as csm  # noqa: E402
from check_topic_repeats import Archive  # noqa: E402

REPO_POSTS = HERE.parents[1] / "_posts"

# 点数の分母を作る、よくある語だけの項目
FILLER = [(f"AI の話題{n}号", f"Claude と AI についての一般的な話{n}。", f"https://example.com/f{n}") for n in range(300)]


def post(items, front=""):
    """items は (見出し, 読みどころ, URL) の組。"""
    body = f"---\nlayout: post\ntitle: \"見出し\"\n{front}---\n\nリード。\n\n"
    for n, (title, note, url) in enumerate(items, 1):
        body += f"{n}. [{title}]({url}) (ソース)<br>\n   {note}\n\n"
    return body


MAIN = [
    ("Anthropic と OpenAI、AI が見つけた暗号の弱点は「差し迫った脅威ではない」", "共同声明で ECDSA の署名の弱点を説明", "https://techcrunch.example/a"),
    ("Ghostty の端末エンジン libghostty が1.0", "C ABI を安定化", "https://main.example/ghostty"),
    ("NVIDIA の決算、売上は前年比2倍", "データセンター向けが伸びた", "https://main.example/nvda"),
]


class FixtureTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / "2026-12-05-news.md").write_text(post(FILLER), encoding="utf-8")
        (self.dir / "2026-12-06-news.md").write_text(post(MAIN), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_check(self, items, front=""):
        p = self.dir / "2026-12-06-news-engineer.md"
        p.write_text(post(items, front), encoding="utf-8")
        return csm.check(p, Archive(self.dir))

    PROFILE = [
        ("Anthropic と OpenAI、暗号の弱点で共同声明", "ECDSA の署名の弱点を共同声明で説明", "https://anthropic.example/x"),
        ("Ghostty の libghostty が1.0に", "端末エンジンを切り出した", "https://main.example/ghostty"),
        ("NVIDIA の新しい GPU の設計", "メモリ帯域を広げた", "https://other.example/gpu"),
    ]

    def test_candidate_for_different_url(self):
        pending, errors, listed = self.run_check(self.PROFILE)
        self.assertEqual(errors, [])
        self.assertEqual(listed, [])
        self.assertEqual([i for i, _, _ in pending], [1])  # 2本目は URL が一致、3本目は社名だけ
        self.assertEqual(pending[0][2][0][0], 1)

    def test_listed_pair_is_not_pending(self):
        pending, errors, listed = self.run_check(self.PROFILE, "shared_with_main: {1: 1}\n")
        self.assertEqual((pending, errors), ([], []))
        self.assertEqual([(i, j, w) for i, _, j, _, _, w in listed], [(1, 1, None)])

    def test_out_of_range(self):
        _, errors, _ = self.run_check(self.PROFILE, "shared_with_main: {1: 4}\n")
        self.assertTrue(any("メインの記事（1〜3 本目）の範囲外" in e for e in errors), errors)
        _, errors, _ = self.run_check(self.PROFILE, "shared_with_main: {4: 1}\n")
        self.assertTrue(any("この投稿の記事（1〜3 本目）の範囲外" in e for e in errors), errors)

    def test_no_shared_terms_is_ng(self):
        # 番号の付け直し漏れで、別の記事を指した組
        _, errors, listed = self.run_check(self.PROFILE, "shared_with_main: {1: 3}\n")
        self.assertEqual(listed, [])
        self.assertTrue(any("1語も重ならない" in e for e in errors), errors)

    def test_shifted_key_needs_review(self):
        # メインの2本目（Ghostty）と同じ出来事の項目を、ずれた番号でメインの1本目に結んでいる。
        # 「Anthropic」が重なるので 0 点にならず NG では拾えない
        items = self.PROFILE + [("Ghostty の libghostty、Anthropic も採用", "端末エンジン", "https://x.example/y")]
        _, errors, listed = self.run_check(items, "shared_with_main: {4: 1}\n")
        self.assertEqual(errors, [])
        self.assertIsNotNone(listed[0][5])

    def test_unmatched_numbered_line_is_ng(self):
        items = self.PROFILE + [("相対リンクの項目", "サイト内", "/news/2026/12/01/news.html")]
        _, errors, _ = self.run_check(items)
        self.assertTrue(any("番号が記事ページとずれる" in e for e in errors), errors)

    def test_bad_format(self):
        for front in ("shared_with_main: [1]\n", "shared_with_main: {1:1}\n", "shared_with_main: {1: 1, 1: 2}\n"):
            _, errors, _ = self.run_check(self.PROFILE, front)
            self.assertEqual(len(errors), 1, front)

    def test_main_post_is_skipped(self):
        self.assertEqual(csm.check(self.dir / "2026-12-06-news.md", Archive(self.dir)), ([], [], []))

    def test_no_main_post(self):
        p = self.dir / "2026-12-04-news-engineer.md"
        p.write_text(post(self.PROFILE, "shared_with_main: {1: 1}\n"), encoding="utf-8")
        _, errors, _ = csm.check(p, Archive(self.dir))
        self.assertEqual(len(errors), 1)

    def test_exit_codes(self):
        p = self.dir / "2026-12-06-news-engineer.md"
        p.write_text(post(self.PROFILE), encoding="utf-8")
        with redirect_stdout(io.StringIO()):
            self.assertEqual(csm.main([str(p)]), 1)
            p.write_text(post(self.PROFILE, "shared_with_main: {1: 1}\n"), encoding="utf-8")
            self.assertEqual(csm.main([str(p)]), 0)
            self.assertEqual(csm.main([]), 2)


class RealPostsTest(unittest.TestCase):
    """#742 の実例。12/06 の1本目（共同声明）は点数 6〜8 で、閾値を 8 に上げると落ちる。

    実例の投稿を後から書き換えて落ちたら、実例を fixture に写してから直す。
    """

    @classmethod
    def setUpClass(cls):
        cls.archive = Archive(REPO_POSTS)

    def test_backfilled_posts_have_no_ng(self):
        for name in ("2026-12-06-news-engineer.md", "2026-12-06-news-entrepreneur.md", "2026-12-06-news-researcher.md"):
            pending, errors, listed = csm.check(REPO_POSTS / name, self.archive)
            self.assertEqual(errors, [], name)
            self.assertIn(1, [i for i, _, _, _, _, _ in listed], name)

    def test_threshold_catches_joint_statement(self):
        p = REPO_POSTS / "2026-12-06-news-researcher.md"
        text = p.read_text(encoding="utf-8").replace("shared_with_main:", "x_shared_with_main:", 1)
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            for src in REPO_POSTS.glob("2026-1[12]-*.md"):
                (d / src.name).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
            (d / p.name).write_text(text, encoding="utf-8")
            pending, _, _ = csm.check(d / p.name, Archive(d))
        self.assertIn(1, [i for i, _, _ in pending])


if __name__ == "__main__":
    unittest.main()
