#!/usr/bin/env python3
"""check_source_hints.py のユニットテスト"""
import tempfile
import unittest
from pathlib import Path

import io
import os
from contextlib import redirect_stdout

from unittest import mock

import check_source_hints
from check_source_hints import (accepted_labels, detect_language,
                                expected_text, is_japanese_locale, items_of,
                                link_languages, malformed_lines_of,
                                probe_languages, resolve, source_tables)

FRONT_MATTER = "---\nlayout: post\ntitle: \"test\"\ndate: 2026-09-19\n---\n"

BY_NAME = {
    "はてブ": [],
    "HN": ["英語"],
    "日経": ["会員限定"],
    "Nature": ["英語", "一部会員限定"],
    "TechCrunch": ["英語"],
}
BY_DOMAIN = {
    "b.hatena.ne.jp": ([], "はてブ"),
    "nikkei.com": (["会員限定"], "日経"),
    "nature.com": (["英語", "一部会員限定"], "Nature"),
    "techcrunch.com": (["英語"], "TechCrunch"),
}
# ソース定義の無いサイトの言語の一覧 (#708)
BY_LINK = {
    "anthropic.com": ["英語"],
    "claude.com": ["英語"],
    "github.blog": ["英語"],
}


def write_post(body: str) -> Path:
    tmp = tempfile.NamedTemporaryFile(
        mode="w", suffix=".md", delete=False, encoding="utf-8")
    tmp.write(FRONT_MATTER + body)
    tmp.close()
    return Path(tmp.name)


class TestItemsOf(unittest.TestCase):
    def test_label_present(self):
        post = write_post(
            "1. [見出し](https://techcrunch.com/a) (TechCrunch・英語)<br>\n"
            "   読みどころ\n")
        self.assertEqual(
            list(items_of(post)),
            [("見出し", "https://techcrunch.com/a", "TechCrunch・英語")])

    def test_missing_label_is_reported_not_skipped(self):
        # ラベルを必須にした正規表現だと、この行は検査から静かに消える。
        # 「ソース表記が丸ごと無い」のは一番捕まえたいケースなので None で返す
        post = write_post("1. [見出し](https://techcrunch.com/a)<br>\n")
        self.assertEqual(
            list(items_of(post)),
            [("見出し", "https://techcrunch.com/a", None)])

    def test_label_after_url_with_parenthesis(self):
        # URL に ")" を含む項目でも、末尾のラベルは取れる
        post = write_post(
            "1. [見出し](https://en.wikipedia.org/wiki/Wax_(disambiguation)) "
            "(はてブ)<br>\n")
        titles = [(t, label) for t, _, label in items_of(post)]
        self.assertEqual(titles, [("見出し", "はてブ")])

    def test_item_without_br(self):
        post = write_post("1. [見出し](https://a.example) (はてブ)\n")
        self.assertEqual(
            list(items_of(post)), [("見出し", "https://a.example", "はてブ")])


class TestMalformedLinesOf(unittest.TestCase):
    def test_bold_link_warns(self):
        post = write_post("1. **[見出し](https://a.example)** (はてブ)<br>\n")
        self.assertEqual(
            list(malformed_lines_of(post)),
            ["1. **[見出し](https://a.example)** (はてブ)<br>"])

    def test_well_formed_item_does_not_warn(self):
        post = write_post("1. [見出し](https://a.example) (はてブ)<br>\n")
        self.assertEqual(list(malformed_lines_of(post)), [])

    def test_prose_line_does_not_warn(self):
        post = write_post("今日は良い天気です。\n")
        self.assertEqual(list(malformed_lines_of(post)), [])


class TestResolve(unittest.TestCase):
    def test_own_domain_matches_own_labels(self):
        self.assertEqual(
            resolve("https://techcrunch.com/a", "TechCrunch", BY_NAME, BY_DOMAIN),
            ["英語"])

    def test_www_prefix_is_ignored(self):
        self.assertEqual(
            resolve("https://www.nikkei.com/a", "日経", BY_NAME, BY_DOMAIN),
            ["会員限定"])

    def test_aggregator_takes_link_target_labels(self):
        # はてブ経由でも、リンク先が日経なら会員限定を出す（#327 の本体）
        self.assertEqual(
            resolve("https://www.nikkei.com/article/X/", "はてブ",
                    BY_NAME, BY_DOMAIN),
            ["会員限定"])

    def test_unknown_domain_falls_back_to_source(self):
        self.assertEqual(
            resolve("https://example.com/a", "はてブ", BY_NAME, BY_DOMAIN), [])

    def test_subdomain_matches(self):
        self.assertEqual(
            resolve("https://blogs.nature.com/a", "はてブ", BY_NAME, BY_DOMAIN),
            ["英語", "一部会員限定"])


class TestResolveLinkLanguages(unittest.TestCase):
    """ソース定義の無い英語サイトに、はてブ経由でも「英語」を付ける (#708)"""

    def hatena(self, url):
        return resolve(url, "はてブ", BY_NAME, BY_DOMAIN, BY_LINK)

    def test_listed_site_gets_its_language(self):
        self.assertEqual(
            self.hatena("https://www.anthropic.com/research/migrating-api-to-rust"),
            ["英語"])
        self.assertEqual(
            self.hatena("https://github.blog/changelog/2026-10-21-x/"), ["英語"])

    def test_subdomain_of_listed_site(self):
        self.assertEqual(
            self.hatena("https://support.claude.com/en/articles/1"), ["英語"])

    def test_japanese_locale_path_is_not_english(self):
        for url in (
            "https://claude.com/ja/resources/articles/the-ai-native-sdlc-playbook",
            "https://platform.claude.com/docs/ja/build-with-claude/x",
            "https://support.claude.com/ja-jp/articles/1",
            "https://www.anthropic.com/jp",
            "https://claude.com/docs?hl=ja",
        ):
            with self.subTest(url=url):
                self.assertEqual(self.hatena(url), [])

    def test_japanese_page_via_english_aggregator(self):
        # HN（英語が既定）経由でも、一覧のサイトの日本語版には「英語」を付けない
        self.assertEqual(
            resolve("https://claude.com/ja/resources/x", "HN", BY_NAME, BY_DOMAIN, BY_LINK),
            [])
        self.assertEqual(
            resolve("https://claude.com/resources/x", "HN", BY_NAME, BY_DOMAIN, BY_LINK),
            ["英語"])

    def test_locale_only_counts_as_whole_segment(self):
        # /japan/ や /jazz/ は日本語版の印ではない
        self.assertEqual(self.hatena("https://www.anthropic.com/japan/news"), ["英語"])
        self.assertEqual(self.hatena("https://claude.com/blog/jazz"), ["英語"])

    def test_unlisted_site_falls_back_to_aggregator(self):
        self.assertEqual(self.hatena("https://example.com/a"), [])
        self.assertEqual(self.hatena("https://notanthropic.com/a"), [])

    def test_source_domain_wins_over_list(self):
        by_link = dict(BY_LINK, **{"nikkei.com": ["英語"]})
        self.assertEqual(
            resolve("https://www.nikkei.com/a", "はてブ", BY_NAME, BY_DOMAIN, by_link),
            ["会員限定"])

    def test_without_list_keeps_old_behaviour(self):
        self.assertEqual(
            resolve("https://www.anthropic.com/a", "はてブ", BY_NAME, BY_DOMAIN), [])


class TestIsJapaneseLocale(unittest.TestCase):
    def test_query_variants(self):
        self.assertTrue(is_japanese_locale("https://a.com/x?hl=ja"))
        self.assertTrue(is_japanese_locale("https://a.com/x?lang=ja_JP"))
        self.assertTrue(is_japanese_locale("https://a.com/x?locale=ja-JP"))
        self.assertFalse(is_japanese_locale("https://a.com/x?hl=en"))
        self.assertFalse(is_japanese_locale("https://a.com/x?q=ja"))

    def test_path(self):
        self.assertTrue(is_japanese_locale("https://www.apple.com/jp/newsroom/x"))
        self.assertTrue(is_japanese_locale("https://about.gitlab.com/ja-jp/blog/x"))
        self.assertFalse(is_japanese_locale("https://a.com/en/x"))


class TestLinkLanguages(unittest.TestCase):
    def load(self, text):
        tmp = tempfile.NamedTemporaryFile(
            mode="w", suffix=".md", delete=False, encoding="utf-8")
        tmp.write(text)
        tmp.close()
        self.addCleanup(os.unlink, tmp.name)
        out = io.StringIO()
        with redirect_stdout(out):
            table = link_languages(BY_DOMAIN, Path(tmp.name))
        return table, out.getvalue()

    def rows(self, *rows):
        # 説明の箇条書きは「## 一覧」より前に置く（実物と同じ形）
        return self.load("# x\n\n- 行の形は `` - `{ドメイン}`: {言語} ``。\n\n## 一覧\n\n"
                         + "".join(r + "\n" for r in rows))

    def test_parses_rows(self):
        table, _ = self.rows("- `anthropic.com`: 英語", "- `example.jp`: 日本語")
        self.assertEqual(table, {"anthropic.com": ["英語"], "example.jp": []})

    def test_explanation_before_section_is_not_an_entry(self):
        table, _ = self.rows("- `anthropic.com`: 英語")
        self.assertEqual(table, {"anthropic.com": ["英語"]})

    def test_malformed_row_is_an_error_not_skipped(self):
        for row in ("- `openai.com`: 英語（2026-11 確認）",
                    "- `openai.com`: 英語 # memo",
                    "- openai.com: 英語"):
            with self.subTest(row=row):
                table, out = self.rows("- `anthropic.com`: 英語", row)
                self.assertIsNone(table)
                self.assertIn("形の崩れた行", out)

    def test_unknown_language_is_an_error(self):
        table, out = self.rows("- `anthropic.com`: English")
        self.assertIsNone(table)
        self.assertIn("English", out)

    def test_rejects_source_domain(self):
        table, out = self.rows("- `nikkei.com`: 英語")
        self.assertIsNone(table)
        self.assertIn("nikkei.com", out)

    def test_rejects_subdomain_of_source_domain(self):
        self.assertIsNone(self.rows("- `asia.nikkei.com`: 英語")[0])

    def test_rejects_www_and_path(self):
        self.assertIsNone(self.rows("- `www.anthropic.com`: 英語")[0])
        self.assertIsNone(self.rows("- `claude.com/ja`: 日本語")[0])

    def test_empty_list_is_an_error(self):
        self.assertIsNone(self.rows()[0])

    def test_missing_section_is_an_error(self):
        self.assertIsNone(self.load("- `anthropic.com`: 英語\n")[0])

    def test_missing_file_is_an_error(self):
        with redirect_stdout(io.StringIO()):
            self.assertIsNone(link_languages(BY_DOMAIN, Path("/nonexistent/x.md")))


class TestRepositoryLinkLanguages(unittest.TestCase):
    """repo の一覧そのものが issue の URL を正しく判定する (#708)"""

    def setUp(self):
        root = Path(__file__).resolve().parents[2]
        cwd = os.getcwd()
        os.chdir(root)
        self.addCleanup(os.chdir, cwd)
        with redirect_stdout(io.StringIO()):
            self.by_name, self.by_domain = source_tables()
            self.by_link = link_languages(self.by_domain)
        self.assertIsNotNone(self.by_link)

    def test_issue_urls(self):
        cases = {
            "https://www.anthropic.com/research/migrating-api-to-rust": ["英語"],
            "https://claude.com/resources/articles/building-always-on-agents": ["英語"],
            "https://github.blog/changelog/2026-10-21-github-cli-x/": ["英語"],
            "https://claude.com/ja/resources/articles/the-ai-native-sdlc-playbook": [],
            "https://www.apple.com/jp/newsroom/2026/10/x/": [],
            # ソース定義のあるサイトは従来どおり
            "https://github.com/a/b": ["英語"],
        }
        for url, want in cases.items():
            with self.subTest(url=url):
                self.assertEqual(
                    resolve(url, "はてブ", self.by_name, self.by_domain, self.by_link),
                    want)

    def test_anthropic_source(self):
        # changelog は claude.com にあるが、日本語版のページを日本語と判定するため記事ドメインに入れない
        cases = {
            ("https://claude.dev/blog/solving-code-review-at-anthropic/", "はてブ"): ["英語"],
            ("https://claude.dev/blog/x/", "Anthropic"): ["英語"],
            ("https://claude.com/changelog/explore-is-now-in-beta", "Anthropic"): ["英語"],
            ("https://claude.com/ja/resources/articles/the-ai-native-sdlc-playbook", "はてブ"): [],
        }
        for (url, name), want in cases.items():
            with self.subTest(url=url, name=name):
                self.assertEqual(
                    resolve(url, name, self.by_name, self.by_domain, self.by_link),
                    want)


class TestMainUsesLinkLanguages(unittest.TestCase):
    """スクリプトとして走らせたときに一覧が効いている（出力そのものを見る）"""

    def run_on(self, label):
        import subprocess
        import sys
        root = Path(__file__).resolve().parents[2]
        post = write_post(
            "1. [Anthropic、API を Rust へ移行]"
            f"(https://www.anthropic.com/research/migrating-api-to-rust) ({label})<br>\n"
            "1. [日本語版](https://claude.com/ja/resources/articles/x) (はてブ)<br>\n")
        self.addCleanup(os.unlink, post)
        return subprocess.run(
            [sys.executable, "-B", str(root / ".claude/scripts/check_source_hints.py"), str(post)],
            cwd=root, capture_output=True, text=True)

    def test_hatena_without_english_is_reported(self):
        r = self.run_on("はてブ")
        self.assertEqual(r.returncode, 1)
        self.assertIn("あるべき「はてブ・英語」", r.stdout)
        self.assertIn("不一致 1 件", r.stdout)

    def test_hatena_with_english_passes(self):
        r = self.run_on("はてブ・英語")
        self.assertEqual(r.returncode, 0, r.stdout)


def page(lang_attr, body):
    lang = f' lang="{lang_attr}"' if lang_attr else ""
    return (f"<!doctype html><html{lang}><head><title>t</title>"
            "<script>var s = 'ひらがなはスクリプトの中なので数えない';</script></head>"
            f"<body>{body}</body></html>")


EN_BODY = "<p>" + "This post explains how the parser works. " * 20 + "</p>"
JA_BODY = "<p>" + "この記事ではパーサーの仕組みを説明します。" * 10 + "</p>"


class TestDetectLanguage(unittest.TestCase):
    """一覧に無いサイトの言語を、開いたページから決める (#726)"""

    def test_english_page(self):
        self.assertEqual(detect_language(page("en", EN_BODY)), "英語")
        self.assertEqual(detect_language(page("en-US", EN_BODY)), "英語")

    def test_japanese_page(self):
        self.assertEqual(detect_language(page("ja", JA_BODY)), "日本語")
        # developer.chrome.com の ?hl=ja は機械翻訳の印付き（ja-x-mtfrom-en）
        self.assertEqual(detect_language(page("ja-x-mtfrom-en", EN_BODY)), "日本語")

    def test_japanese_page_with_english_lang_attr(self):
        # speakerdeck の日本語スライドは lang="en"（実測 11月の4件）
        self.assertEqual(detect_language(page("en", JA_BODY + EN_BODY)), "日本語")

    def test_no_lang_attr_is_judged_by_text(self):
        self.assertEqual(detect_language(page(None, EN_BODY)), "英語")
        self.assertEqual(detect_language(page(None, JA_BODY)), "日本語")

    def test_script_text_is_not_counted(self):
        # script 内のかなを数えると、英語のページでも「決められない」になる
        self.assertEqual(detect_language(page("en", EN_BODY)), "英語")

    def test_other_languages_from_lang(self):
        self.assertEqual(detect_language(page("zh-CN", "<p>中文内容</p>")), "中国語")
        self.assertEqual(detect_language(page("ko", "<p>내용</p>")), "韓国語")
        # かなが混ざれば中国語と決めない（雛形のまま zh の日本語ページ）
        self.assertNotEqual(detect_language(page("zh", "<p>これは日本語</p>")), "中国語")

    def test_undecidable(self):
        # 英語の lang に少しだけかな: 引用か日本語ページか決めきれない
        self.assertIsNone(detect_language(page("en", EN_BODY + "<p>こんにちは</p>")))
        # 英語・日本語・OTHER_LANGUAGES 以外
        self.assertIsNone(detect_language(page("de", "<p>Inhalt</p>")))
        # lang も本文もほぼ無い
        self.assertIsNone(detect_language(page(None, "<p>Hi</p>")))
        # 雛形のまま lang="en" で JS が描く日本語アプリ（見えるのはタイトルの漢字だけ）
        self.assertIsNone(detect_language(
            '<html lang="en"><head><title>家計簿</title></head><body><div id="root"></div></body></html>'))


class TestProbeLanguages(unittest.TestCase):
    def test_fetch_error_is_a_reason_not_a_crash(self):
        def fetch(url):
            if "broken" in url:
                raise OSError("HTTP Error 403: Forbidden")
            return page("en", EN_BODY)
        got = probe_languages(["https://a.example/x", "https://broken.example/"], fetch)
        self.assertEqual(got["https://a.example/x"], ("英語", None))
        self.assertIsNone(got["https://broken.example/"][0])
        self.assertIn("403", got["https://broken.example/"][1])


class TestFetchPage(unittest.TestCase):
    """リンク先を開く経路は記事ページ取得と同じ UA・同じ robots.txt の照合（週次 audit 2026-12-06）"""

    class FakeResponse:
        headers = mock.Mock(get_content_charset=lambda: "utf-8", get=lambda *_: "")

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def read(self, _n=None):
            return b"<html lang='en'><body>Hello</body></html>"

    def test_robots_denial_raises_without_opening_the_page(self):
        fetcher = mock.Mock(USER_AGENT="x (compatible; ha1f-news/1.0)")
        fetcher._robots_allows.return_value = False
        with mock.patch.object(check_source_hints, "_article_fetcher", return_value=fetcher), \
                mock.patch.object(check_source_hints.urllib.request, "urlopen") as opened:
            with self.assertRaises(PermissionError) as ctx:
                check_source_hints.fetch_page("https://deny.example/a")
        self.assertIn("robots.txt", str(ctx.exception))
        opened.assert_not_called()
        fetcher._robots_allows.assert_called_once_with("https://deny.example/a")

    def test_page_is_opened_with_the_article_fetcher_user_agent(self):
        fetcher = mock.Mock(USER_AGENT="Mozilla/5.0 (compatible; ha1f-news/1.0; +https://example/)")
        fetcher._robots_allows.return_value = True
        with mock.patch.object(check_source_hints, "_article_fetcher", return_value=fetcher), \
                mock.patch.object(check_source_hints.urllib.request, "urlopen",
                                  return_value=self.FakeResponse()) as opened:
            html = check_source_hints.fetch_page("https://ok.example/a")
        self.assertIn("Hello", html)
        req = opened.call_args.args[0]
        self.assertEqual(req.get_header("User-agent"), fetcher.USER_AGENT)

    def test_real_article_fetcher_has_product_token_and_robots(self):
        root = Path(__file__).resolve().parents[2]
        cwd = os.getcwd()
        os.chdir(root)
        self.addCleanup(os.chdir, cwd)
        check_source_hints._article_fetcher.cache_clear()
        fetcher = check_source_hints._article_fetcher()
        self.assertIn("ha1f-news", fetcher.USER_AGENT)
        self.assertTrue(callable(fetcher._robots_allows))


class TestAcceptedLabels(unittest.TestCase):
    def labels(self, url, name="はてブ", probed=None):
        return accepted_labels(url, name, BY_NAME, BY_DOMAIN, BY_LINK, probed)

    def test_offline_unlisted_site_accepts_both(self):
        # CI は開かないので、はてブのままでも・英語付きでも通す
        self.assertEqual(self.labels("https://malspark.com/blog/x"), ([[], ["英語"]], None))

    def test_probe_decides(self):
        url = "https://malspark.com/blog/x"
        self.assertEqual(self.labels(url, probed={url: ("英語", None)}), ([["英語"]], None))
        self.assertEqual(self.labels(url, probed={url: ("日本語", None)}), ([[]], None))

    def test_probe_undecided_accepts_both_with_reason(self):
        url = "https://malspark.com/blog/x"
        wants, reason = self.labels(url, probed={url: (None, "開けません: 403")})
        self.assertEqual(wants, [[], ["英語"]])
        self.assertIn("403", reason)

    def test_listed_and_source_domains_are_not_probed(self):
        for url in ("https://www.anthropic.com/news/x", "https://www.nikkei.com/article/x",
                    "https://b.hatena.ne.jp/entry/x"):
            wants, reason = self.labels(url, probed={})
            self.assertEqual(len(wants), 1, url)
            self.assertIsNone(reason)

    def test_japanese_urls_are_decided_without_opening(self):
        # 開けなくても（probed に無くても）日本語に決まる
        for url in ("https://developer.chrome.com/blog/x?hl=ja", "https://news.yahoo.co.jp/articles/x",
                    "https://example.com/ja/docs/x"):
            self.assertEqual(self.labels(url, probed={}), ([[]], None), url)

    def test_english_aggregator_is_not_probed(self):
        # HN は既定が英語なので、言語で表記が変わる対象にしない
        self.assertEqual(self.labels("https://malspark.com/x", name="HN", probed={}),
                         ([["英語"]], None))

    def test_english_aggregator_takes_other_language_from_probe(self):
        # HN 経由でも、開いて中国語と分かったページは「英語」でなく「中国語」
        url = "https://api-docs.deepseek.com/zh-cn/updates/"
        self.assertEqual(self.labels(url, name="HN", probed={url: ("中国語", None)}),
                         ([["中国語"]], None))
        self.assertEqual(self.labels(url, name="HN", probed={url: ("英語", None)}),
                         ([["英語"]], None))

    def test_english_aggregator_offline_accepts_other_languages(self):
        # CI は開かないので、既定の英語に加えて差し替えた言語も通す
        wants, reason = self.labels("https://malspark.com/x", name="HN")
        self.assertEqual(wants[0], ["英語"])
        self.assertIn(["中国語"], wants)
        self.assertIsNone(reason)


class TestMainProbeLang(unittest.TestCase):
    """--probe-lang でスクリプトの判定が変わる（ネットワークは差し替える）"""

    def run_main(self, label, html, probe=True):
        root = Path(__file__).resolve().parents[2]
        post = write_post(
            f"1. [GGUF にマルウェア](https://malspark.com/blog/malicious-gguf/) ({label})<br>\n")
        self.addCleanup(os.unlink, post)
        cwd = os.getcwd()
        os.chdir(root)
        self.addCleanup(os.chdir, cwd)
        out = io.StringIO()
        with mock.patch.object(check_source_hints, "fetch_page", return_value=html) as f, \
                redirect_stdout(out):
            rc = check_source_hints.main((["--probe-lang"] if probe else []) + [str(post)])
        return rc, out.getvalue(), f

    def test_english_page_labelled_hatena_is_stopped(self):
        rc, out, _ = self.run_main("はてブ", page("en", EN_BODY))
        self.assertEqual(rc, 1)
        self.assertIn("あるべき「はてブ・英語」", out)

    def test_english_label_on_japanese_page_is_stopped(self):
        rc, out, _ = self.run_main("はてブ・英語", page("ja", JA_BODY))
        self.assertEqual(rc, 1)
        self.assertIn("あるべき「はてブ」", out)

    def test_correct_label_passes(self):
        rc, out, _ = self.run_main("はてブ・英語", page("en", EN_BODY))
        self.assertEqual(rc, 0, out)

    def test_chinese_page_via_hn_needs_chinese_label(self):
        zh = "<html lang='zh-CN'><body>" + "深度求索更新了模型。" * 30 + "</body></html>"
        rc, out, _ = self.run_main("HN・英語", zh)
        self.assertEqual(rc, 1)
        self.assertIn("あるべき「HN・中国語」", out)
        rc, out, _ = self.run_main("HN・中国語", zh)
        self.assertEqual(rc, 0, out)

    def test_unopenable_page_warns_and_passes(self):
        root = Path(__file__).resolve().parents[2]
        post = write_post("1. [英語の記事](https://malspark.com/blog/x/) (はてブ)<br>\n")
        self.addCleanup(os.unlink, post)
        cwd = os.getcwd()
        os.chdir(root)
        self.addCleanup(os.chdir, cwd)
        out = io.StringIO()
        with mock.patch.object(check_source_hints, "fetch_page",
                               side_effect=OSError("HTTP Error 403: Forbidden")), redirect_stdout(out):
            rc = check_source_hints.main(["--probe-lang", str(post)])
        self.assertEqual(rc, 0, out.getvalue())
        self.assertIn("WARN", out.getvalue())
        self.assertIn("言語を確かめられない", out.getvalue())
        self.assertIn("403", out.getvalue())
        self.assertIn("開いて英語なら", out.getvalue())

    def test_robots_denied_page_is_left_as_is(self):
        root = Path(__file__).resolve().parents[2]
        post = write_post("1. [英語の記事](https://malspark.com/blog/x/) (はてブ)<br>\n")
        self.addCleanup(os.unlink, post)
        cwd = os.getcwd()
        os.chdir(root)
        self.addCleanup(os.chdir, cwd)
        out = io.StringIO()
        with mock.patch.object(check_source_hints, "fetch_page",
                               side_effect=PermissionError(
                                   "robots.txt がこの User-Agent の取得を許可していません")), \
                redirect_stdout(out):
            rc = check_source_hints.main(["--probe-lang", str(post)])
        self.assertEqual(rc, 0, out.getvalue())
        self.assertIn("開かずに表記のまま通す", out.getvalue())
        self.assertNotIn("開いて英語なら", out.getvalue())

    def test_without_flag_nothing_is_fetched(self):
        rc, out, f = self.run_main("はてブ", page("en", EN_BODY), probe=False)
        self.assertEqual(rc, 0, out)
        f.assert_not_called()


class TestSourceTablesOutsideRoot(unittest.TestCase):
    def test_no_sources_is_an_error_not_an_empty_table(self):
        cwd = os.getcwd()
        with tempfile.TemporaryDirectory() as d:
            os.chdir(d)
            try:
                out = io.StringIO()
                with redirect_stdout(out):
                    self.assertEqual(source_tables(), (None, None))
            finally:
                os.chdir(cwd)
        self.assertIn("ソース定義がありません", out.getvalue())


class TestExpectedText(unittest.TestCase):
    def test_no_labels(self):
        self.assertEqual(expected_text("Publickey", []), "Publickey")

    def test_single_label(self):
        self.assertEqual(expected_text("TechCrunch", ["英語"]), "TechCrunch・英語")

    def test_two_labels_joined_with_slash(self):
        self.assertEqual(
            expected_text("Nature", ["英語", "一部会員限定"]),
            "Nature・英語/一部会員限定")


if __name__ == "__main__":
    unittest.main()
