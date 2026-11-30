import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import render_email_body as r

SCRIPT = Path(__file__).parent / "render_email_body.py"
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / ".claude" / "skills" / "curate-news" / "output"


def out_tmp():
    """gitignore 対象の curate-news/output/ の下に一時ディレクトリを作る（スクリプトはここしか受け付けない）。"""
    OUT.mkdir(parents=True, exist_ok=True)
    return tempfile.TemporaryDirectory(dir=OUT)


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True)
SAMPLE = """## ニュース (2026-10-11 07:00 JST)

Aが<b>Bを発表</b>した。要点は2つ。

1. [A、Bを発表](https://example.com/a?x=1&y=2) (TechCrunch・英語)<br>
   発表内容の要点。

2. [C社の決算](https://example.com/c) (日経・会員限定)<br>
   売上の内訳。
"""


FOOTER = {"sender": "運営<者>", "unsubscribe_url": "{{ unsubscribe_url }}", "lines": ["問い合わせ: info@example.com"]}


class FooterTest(unittest.TestCase):
    def write(self, d, data):
        f = Path(d) / "footer.json"
        f.write_text(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return f

    def test_cli_puts_sender_and_unsubscribe_in_both_html_and_text(self):
        with out_tmp() as t, tempfile.TemporaryDirectory() as priv:  # フッタは output/ の外（private repo 側）に置ける
            src = Path(t) / "2026-10-11-abc.md"
            src.write_text(SAMPLE, encoding="utf-8")
            p = run(src, "--footer", self.write(priv, FOOTER))
            self.assertEqual(p.returncode, 0, p.stderr)
            h = (Path(t) / "2026-10-11-abc.html").read_text(encoding="utf-8")
            txt = (Path(t) / "2026-10-11-abc.txt").read_text(encoding="utf-8")
        self.assertIn("このメールは 運営&lt;者&gt; がお送りしています。", h)
        self.assertIn('配信を停止する（今後受け取らない）場合: <a href="{{ unsubscribe_url }}">', h)
        self.assertIn("問い合わせ: info@example.com", h)
        self.assertIn(r.FOOTER_MARK, h)
        self.assertLess(h.index("C社の決算"), h.index("がお送りしています"))
        self.assertIn("このメールは 運営<者> がお送りしています。", txt)
        self.assertIn("配信を停止する（今後受け取らない）場合: {{ unsubscribe_url }}", txt)
        self.assertIn("問い合わせ: info@example.com", txt)
        self.assertTrue(txt.rstrip().endswith("問い合わせ: info@example.com"))

    def test_https_url_is_accepted(self):
        with tempfile.TemporaryDirectory() as d:
            f = r.load_footer(self.write(d, {"sender": "運営者", "unsubscribe_url": "https://example.com/u?id=1&x=2"}))
        self.assertEqual(f["lines"], [])
        self.assertIn('href="https://example.com/u?id=1&amp;x=2"', r.render_html(r.parse(SAMPLE), f))

    def test_without_footer_nothing_is_added(self):
        self.assertNotIn("お送りしています", r.render_html(r.parse(SAMPLE)))
        # 印は記事由来の文字列からは作れない（エスケープされる）
        forged = SAMPLE.replace("Aが", r.FOOTER_MARK + "Aが")
        self.assertNotIn(r.FOOTER_MARK, r.render_html(r.parse(forged)))
        self.assertNotIn("お送りしています", r.render_text(r.parse(SAMPLE)))

    def test_missing_or_invalid_footer_fails(self):
        bad = [
            "{",
            [],
            {"unsubscribe_url": "{{ unsubscribe_url }}"},
            {"sender": "", "unsubscribe_url": "{{ unsubscribe_url }}"},
            {"sender": "a\nb", "unsubscribe_url": "{{ unsubscribe_url }}"},
            {"sender": "運営者"},
            {"sender": "運営者", "unsubscribe_url": "  "},
            {"sender": "運営者", "unsubscribe_url": "http://example.com/u"},
            {"sender": "運営者", "unsubscribe_url": "javascript:alert(1)"},
            {"sender": "運営者", "unsubscribe_url": "{{ subscriber.email }}"},
            {"sender": "運営者", "unsubscribe_url": "{{ unsubscribe_url }}\" onclick=\"x"},
            {"sender": "運営者", "unsubscribe_url": "{{ unsubscribe_url }}", "lines": [""]},
            {"sender": "運営者", "unsubscribe_url": "{{ unsubscribe_url }}", "lines": "住所"},
        ]
        with tempfile.TemporaryDirectory() as d:
            for data in bad:
                with self.assertRaises(ValueError, msg=data):
                    r.load_footer(self.write(d, data))
            with self.assertRaises(ValueError):
                r.load_footer(Path(d) / "none.json")
        with out_tmp() as t:
            src = Path(t) / "2026-10-11-abc.md"
            src.write_text(SAMPLE, encoding="utf-8")
            p = run(src, "--footer", Path(t) / "none.json")
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("フッタを読めない", p.stderr)
            self.assertFalse((Path(t) / "2026-10-11-abc.html").exists())


class RenderTest(unittest.TestCase):
    def cleanup_if_new(self, path):
        """実装が壊れて repo 内の実パスに書いてしまったとき、テスト前に無かったものだけ消す。"""
        if not path.exists():
            self.addCleanup(lambda: shutil.rmtree(path) if path.is_dir() else path.unlink(missing_ok=True))

    def test_parse(self):
        d = r.parse(SAMPLE)
        self.assertEqual(len(d["items"]), 2)
        self.assertEqual(d["items"][0]["source"], "TechCrunch・英語")
        self.assertEqual(d["items"][1]["note"], "売上の内訳。")
        self.assertIn("要点は2つ", d["lead"])

    def test_html_escapes_and_links(self):
        h = r.render_html(r.parse(SAMPLE))
        self.assertIn("&lt;b&gt;Bを発表&lt;/b&gt;", h)
        self.assertNotIn("<b>", h)
        self.assertIn('href="https://example.com/a?x=1&amp;y=2"', h)

    def test_text(self):
        t = r.render_text(r.parse(SAMPLE))
        self.assertIn("1. A、Bを発表 (TechCrunch・英語)", t)
        self.assertIn("   https://example.com/c", t)

    def test_deterministic(self):
        d = r.parse(SAMPLE)
        self.assertEqual(r.render_html(d), r.render_html(r.parse(SAMPLE)))
        self.assertEqual(r.render_text(d), r.render_text(r.parse(SAMPLE)))

    def test_cli_writes_next_to_input(self):
        with out_tmp() as t:
            src = Path(t) / "2026-10-11-abc.md"
            src.write_text(SAMPLE, encoding="utf-8")
            p = run(src)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertTrue((Path(t) / "2026-10-11-abc.html").exists())
            self.assertTrue((Path(t) / "2026-10-11-abc.txt").exists())

    def test_cli_accepts_subdir_of_output(self):
        with out_tmp() as t:
            src = Path(t) / "in.md"
            src.write_text(SAMPLE, encoding="utf-8")
            p = run(src, "--out-dir", Path(t) / "mail")
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertTrue((Path(t) / "mail" / "in.html").exists())

    def test_refuses_input_in_dir_merely_named_output(self):
        # パスのどこかに `output` があるだけ（gitignore されない）では通さない
        with tempfile.TemporaryDirectory() as t:
            for d in ("output", "_posts/output", "docs/output"):
                src = Path(t) / d / "in.md"
                src.parent.mkdir(parents=True, exist_ok=True)
                src.write_text(SAMPLE, encoding="utf-8")
                p = run(src)
                self.assertNotEqual(p.returncode, 0, d)
                self.assertEqual(sorted(x.name for x in src.parent.iterdir() if x.is_file()), ["in.md"], d)

    def test_refuses_real_posts_dir(self):
        posts = sorted((ROOT / "_posts").glob("*.md"))
        if not posts:
            self.skipTest("no posts")
        before = sorted(x.name for x in posts[0].parent.iterdir())
        p = run(posts[0])
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(before, sorted(x.name for x in posts[0].parent.iterdir()))

    def test_refuses_out_dir_outside_curate_output(self):
        # review 指摘 (PR #537) の実例: repo 内の `output` という名前の公開されうる場所
        with out_tmp() as t:
            src = Path(t) / "in.md"
            src.write_text(SAMPLE, encoding="utf-8")
            with tempfile.TemporaryDirectory() as other:
                targets = [Path(other) / d for d in ("_site", "x", "output")]
                targets += [ROOT / "_posts" / "output", ROOT / "output", ROOT / "docs" / "output", ROOT / "assets" / "output"]
                for d in targets:
                    self.cleanup_if_new(d)
                    existed = d.exists()
                    p = run(src, "--out-dir", d)
                    self.assertNotEqual(p.returncode, 0, d)
                    self.assertEqual(d.exists(), existed, d)
                    self.assertFalse((d / "in.html").exists(), d)

    def test_refuses_dotdot_escape(self):
        with out_tmp() as t:
            src = Path(t) / "in.md"
            src.write_text(SAMPLE, encoding="utf-8")
            self.cleanup_if_new(OUT.parent / "output-x")
            p = run(src, "--out-dir", OUT / ".." / "output-x")
            self.assertNotEqual(p.returncode, 0)
            self.assertFalse((OUT.parent / "output-x").exists())

    def test_refuses_symlinks_out_of_output(self):
        # resolve でなく字面で判定すると、output/ 内の symlink 経由で外に書ける・外を読める
        with out_tmp() as t, tempfile.TemporaryDirectory() as outside:
            t, outside = Path(t), Path(outside)
            src = t / "in.md"
            src.write_text(SAMPLE, encoding="utf-8")
            (t / "linkdir").symlink_to(outside, target_is_directory=True)
            p = run(src, "--out-dir", t / "linkdir")
            self.assertNotEqual(p.returncode, 0)
            (t / "in.html").symlink_to(outside / "evil.html")
            p = run(src)
            self.assertNotEqual(p.returncode, 0)
            (t / "in.html").unlink()
            ext = outside / "post.md"
            ext.write_text(SAMPLE, encoding="utf-8")
            (t / "post.md").symlink_to(ext)
            p = run(t / "post.md")
            self.assertNotEqual(p.returncode, 0)
            self.assertEqual(sorted(x.name for x in outside.iterdir()), ["post.md"])

    def test_refuses_overwriting_input(self):
        with out_tmp() as t:
            src = Path(t) / "x.html"
            src.write_text(SAMPLE, encoding="utf-8")
            p = run(src)
            self.assertNotEqual(p.returncode, 0)
            self.assertEqual(src.read_text(encoding="utf-8"), SAMPLE)

    def test_url_with_paren_and_same_line_note(self):
        d = r.parse("## h\n\nlead\n\n1. [Foo (bar)](https://en.wikipedia.org/wiki/Foo_(bar)) (Wiki)<br>\n   要約A。\n\n2. [S](https://e.com/d) (S)<br>要約D\n")
        self.assertEqual([i["url"] for i in d["items"]], ["https://en.wikipedia.org/wiki/Foo_(bar)", "https://e.com/d"])
        self.assertEqual(d["items"][1]["note"], "要約D")
        self.assertEqual(d["lead"], "lead")

    def test_dropped_item_fails(self):
        with out_tmp() as t:
            src = Path(t) / "in.md"
            src.write_text(SAMPLE + "\n3. 壊れた行\n", encoding="utf-8")
            p = run(src)
            self.assertNotEqual(p.returncode, 0)

    def test_empty_input_fails(self):
        with out_tmp() as t:
            src = Path(t) / "in.md"
            src.write_text("## x\n\nlead\n", encoding="utf-8")
            p = run(src)
            self.assertNotEqual(p.returncode, 0)

    def test_default_output_dir_is_gitignored(self):
        # 出力（html/txt）が公開 repo に入らないこと: curate-news の output/ は gitignore 対象
        for rel in ("2026-10-11-abc.md", "2026-10-11-abc.html", "2026-10-11-abc.txt", "mail/x.html"):
            p = subprocess.run(
                ["git", "check-ignore", "-q", f".claude/skills/curate-news/output/{rel}"],
                cwd=ROOT,
            )
            self.assertEqual(p.returncode, 0, rel)


class SubjectTest(unittest.TestCase):
    """件名（<title>）と先頭の見出しがフィード名とその日の内容を表し、日付だけの汎用文に戻らない (#703)。"""

    ENGINEER_1124 = SAMPLE.replace("2026-10-11", "2026-11-24")
    ENGINEER_1125 = """## ニュース (2026-11-25 07:00 JST)

リード。

1. [OpenAI、エージェント向けに Git を拡張する「Pando」](https://example.com/p) (OpenAI)<br>
   同時 push に耐える。

2. [jQuery 4.1 リリース](https://example.com/j) (jQuery Blog・英語)<br>
   互換性の改善。

3. [ExtendDB 1.0](https://example.com/x) (HN・英語)<br>
   DynamoDB 互換。
"""

    def render(self, text, *args):
        with out_tmp() as t:
            src = Path(t) / "2026-11-25-abc.md"
            src.write_text(text, encoding="utf-8")
            p = run(src, *args)
            self.assertEqual(p.returncode, 0, p.stderr)
            h = (Path(t) / "2026-11-25-abc.html").read_text(encoding="utf-8")
            txt = (Path(t) / "2026-11-25-abc.txt").read_text(encoding="utf-8")
        title = r.html.unescape(re.search(r"<title>(.*?)</title>", h).group(1))
        h2 = r.html.unescape(re.search(r"<h2[^>]*>(.*?)</h2>", h).group(1))
        return title, h2, txt.splitlines()[0]

    def test_subject_has_feed_name_top_story_count_and_date(self):
        title, h2, first = self.render(self.ENGINEER_1125, "--name", "ソフトウェアエンジニア")
        self.assertEqual(title, "ソフトウェアエンジニア｜OpenAI、エージェント向けに Git を拡張する「Pando」ほか2本（11/25）")
        # テキスト版・HTML 版の先頭の見出しも件名と同じ
        self.assertEqual(h2, title)
        self.assertEqual(first, title)

    def test_subject_differs_by_feed_and_by_day(self):
        subjects = {
            self.render(text, "--name", name)[0]
            for text in (self.ENGINEER_1124, self.ENGINEER_1125)
            for name in ("ソフトウェアエンジニア", "研究者")
        }
        self.assertEqual(len(subjects), 4, subjects)

    def test_subject_never_falls_back_to_generic_heading(self):
        for args in ((), ("--name", "研究者")):
            for text in (SAMPLE, self.ENGINEER_1125, SAMPLE.replace("## ニュース (2026-10-11 07:00 JST)\n", "")):
                title, h2, first = self.render(text, *args)
                self.assertNotIn("ニュース (", title)
                self.assertNotIn("JST", title)
                self.assertIn("A、Bを発表" if text is not self.ENGINEER_1125 else "Pando", title)
                self.assertEqual((h2, first), (title, title))

    def test_without_name_subject_starts_with_top_story(self):
        title, _, _ = self.render(SAMPLE)
        self.assertEqual(title, "A、Bを発表ほか1本（10/11）")

    def test_long_top_title_is_cut_and_single_item_has_no_count(self):
        long = "あ" * 60
        text = f"## ニュース (2026-11-25 07:00 JST)\n\n1. [{long}](https://example.com/l) (X)<br>\n   要約。\n"
        title, _, _ = self.render(text, "--name", "研究者")
        self.assertEqual(title, "研究者｜" + "あ" * (r.TOP_TITLE_MAX - 1) + "…（11/25）")

    def test_html_in_subject_is_escaped(self):
        with out_tmp() as t:
            src = Path(t) / "x.md"
            src.write_text(SAMPLE.replace("A、Bを発表", "A<b>B</b>"), encoding="utf-8")
            self.assertEqual(run(src, "--name", "<研究者>").returncode, 0)
            h = (Path(t) / "x.html").read_text(encoding="utf-8")
        self.assertIn("<title>&lt;研究者&gt;｜A&lt;b&gt;B&lt;/b&gt;ほか1本（10/11）</title>", h)

    def test_bad_name_is_rejected(self):
        with out_tmp() as t:
            src = Path(t) / "x.md"
            src.write_text(SAMPLE, encoding="utf-8")
            for bad in ("", "  ", "a\nb", "x" * (r.NAME_MAX + 1)):
                self.assertNotEqual(run(src, "--name", bad).returncode, 0, repr(bad))


class SerendipityTest(unittest.TestCase):
    """末尾の「セレンディピティ枠:」行の番号の記事にだけ、サイトと同じ印が付く (#704)。"""

    LABEL = "興味の外から、視野を広げる1本"  # サイトの _layouts/post.html と同じ文言。モジュールの定数から作らない
    THREE = """## ニュース (2026-11-25 07:00 JST)

リード。

1. [一本目](https://example.com/1) (HN・英語)<br>
   一の要点。

2. [二本目](https://example.com/2) (日経)<br>
   二の要点。

3. [三本目](https://example.com/3) (X)
"""

    def render(self, text):
        with out_tmp() as t:
            src = Path(t) / "s.md"
            src.write_text(text, encoding="utf-8")
            p = run(src)
            self.assertEqual(p.returncode, 0, p.stderr)
            return ((Path(t) / "s.txt").read_text(encoding="utf-8"),
                    (Path(t) / "s.html").read_text(encoding="utf-8"))

    def blocks(self, txt, h):
        """記事ごとの（テキスト版の塊, HTML の <li>）"""
        tb = re.split(r"\n(?=\d+\. )", txt.split("\n\n", 2)[2])
        hb = re.findall(r"<li[^>]*>.*?</li>", h, re.S)
        return tb, hb

    def test_only_picked_items_get_the_label_in_text_and_html(self):
        txt, h = self.render(self.THREE + "\nセレンディピティ枠: 2\n")
        tb, hb = self.blocks(txt, h)
        self.assertEqual((len(tb), len(hb)), (3, 3))
        self.assertEqual([self.LABEL in b for b in tb], [False, True, False])
        self.assertEqual([self.LABEL in b for b in hb], [False, True, False])
        # 印は見出しの後・読みどころの前。読みどころは残る
        self.assertLess(tb[1].index("二本目"), tb[1].index(self.LABEL))
        self.assertLess(tb[1].index(self.LABEL), tb[1].index("二の要点"))
        self.assertLess(hb[1].index("二本目"), hb[1].index(self.LABEL))
        self.assertLess(hb[1].index(self.LABEL), hb[1].index("二の要点"))
        # 行そのものは本文（リード・記事）に漏れない
        self.assertNotIn("セレンディピティ", txt + h)

    def test_multiple_numbers_and_item_without_note(self):
        txt, h = self.render(self.THREE + "\nセレンディピティ枠: 1, 3\n")
        tb, hb = self.blocks(txt, h)
        self.assertEqual([self.LABEL in b for b in tb], [True, False, True])
        self.assertEqual([self.LABEL in b for b in hb], [True, False, True])

    def test_no_line_or_out_of_range_renders_as_before(self):
        base = self.render(self.THREE)
        self.assertNotIn(self.LABEL, base[0] + base[1])
        for tail in ("セレンディピティ枠: 4", "セレンディピティ枠: 0", "セレンディピティ枠: x", "セレンディピティ枠:"):
            self.assertEqual(self.render(self.THREE + "\n" + tail + "\n"), base, tail)

    def test_notation_variants_still_mark(self):
        expect = [False, True, True]
        for line in ("セレンディピティ枠: 2，3", "セレンディピティ枠：２、３", "セレンディピティ枠: [2, 3]",
                     "セレンディピティ枠: 2（宇宙）, 3", "- セレンディピティ枠: 2・3", "**セレンディピティ枠**: #2 #3"):
            txt, h = self.render(self.THREE + "\n" + line + "\n")
            tb, hb = self.blocks(txt, h)
            self.assertEqual([self.LABEL in b for b in tb], expect, line)
            self.assertEqual([self.LABEL in b for b in hb], expect, line)
            self.assertNotIn("セレンディピティ", txt + h, line)

    def test_unreadable_or_out_of_range_warns_but_succeeds(self):
        for tail in ("セレンディピティ枠: 4", "セレンディピティ枠: x"):
            with out_tmp() as t:
                src = Path(t) / "w.md"
                src.write_text(self.THREE + "\n" + tail + "\n", encoding="utf-8")
                p = run(src)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("警告", p.stderr, tail)
        with out_tmp() as t:
            src = Path(t) / "w.md"
            src.write_text(self.THREE + "\nセレンディピティ枠: 2\n", encoding="utf-8")
            self.assertNotIn("警告", run(src).stderr)

    def test_line_before_items_does_not_enter_lead(self):
        text = self.THREE.replace("リード。", "リード。\n\nセレンディピティ枠: 3")
        txt, h = self.render(text)
        self.assertNotIn("セレンディピティ", txt + h)
        self.assertEqual([self.LABEL in b for b in self.blocks(txt, h)[0]], [False, False, True])


class LinkDomainTest(unittest.TestCase):
    """ラベルの媒体とリンク先が違う項目だけ、HTML 版に遷移先のドメインを出す (#722。サイトの #183 と同じ判定)。"""

    POST = """## ニュース (2026-11-30 07:00 JST)

1. [欧州のメール事業](https://www.jannis.io/why) (HN・英語)<br>
   読みどころ1。

2. [新興ロケット](https://techcrunch.com/2026/11/29/a/) (TechCrunch・英語)<br>
   読みどころ2。

3. [AI の記事](https://www.itmedia.co.jp/news/x.html) (ITmedia)<br>
   読みどころ3。

4. [はてブ経由](https://gihyo.jp/article/1) (はてブ)<br>
   読みどころ4。
"""

    def setUp(self):
        r._domain_judge.cache_clear()
        self.addCleanup(r._domain_judge.cache_clear)

    def items(self, h):
        return re.findall(r"<li[^>]*>(.*?)</li>", h, re.S)

    def test_shown_only_where_label_and_host_differ(self):
        li = self.items(r.render_html(r.parse(self.POST)))
        self.assertEqual(len(li), 4)
        self.assertIn("</a> <span style=\"font-size:13px;color:#666;\">↗ jannis.io</span> <span style=\"color:#666;\">(HN・英語)</span>", li[0])
        self.assertIn("↗ gihyo.jp</span>", li[3])
        # 媒体ラベルの項目にはドメインを足さない（#294 の二重表示）
        for i in (1, 2):
            self.assertNotIn("↗", li[i])
            self.assertNotIn("techcrunch.com</span>", li[i])

    def test_text_unchanged(self):
        t = r.render_text(r.parse(self.POST))
        self.assertNotIn("↗", t)
        self.assertIn("1. 欧州のメール事業 (HN・英語)\n   読みどころ1。\n   https://www.jannis.io/why\n", t)

    def test_no_label(self):
        doc = r.parse("1. [ラベル無し](https://www.example.org/x)\n")
        self.assertIn("↗ example.org</span>", r.render_html(doc))

    def test_missing_table_still_renders(self):
        with tempfile.TemporaryDirectory() as d:
            orig = r.SOURCE_DOMAINS
            r.SOURCE_DOMAINS = Path(d) / "none.json"
            try:
                h = r.render_html(r.parse(self.POST))
            finally:
                r.SOURCE_DOMAINS = orig
        self.assertNotIn("↗", h)
        self.assertEqual(len(self.items(h)), 4)

    def test_matches_site_rule_for_subdomains_and_unknown_labels(self):
        # 表のドメインのサブドメインは一致（ITmedia → www.itmedia.co.jp）、表に無いラベルは語がホストに含まれれば一致
        self.assertEqual(r.link_domain("https://www.itmedia.co.jp/x", "ITmedia"), "")
        self.assertEqual(r.link_domain("https://www.theverge.com/x", "The Verge"), "")
        self.assertEqual(r.link_domain("https://news.ycombinator.com/item?id=1", "HN・英語"), "")
        self.assertEqual(r.link_domain("https://www.tokyo-np.co.jp/x", "東京新聞"), "tokyo-np.co.jp")


if __name__ == "__main__":
    unittest.main()
