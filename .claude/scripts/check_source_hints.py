#!/usr/bin/env python3
"""記事リストのソース表記に、読者向け属性（言語・購読）が付いているか検証する (#327)。

読者はリンクを開くまで、着地先が外国語か・購読が必要かを知る手段がない。
属性はソース定義 (`.claude/skills/curate-news/references/sources/*.md`) の
「読者向け属性」で決まるので、投稿側の表記がそれと一致しているかを機械で確かめる。

アグリゲータ（はてブ・HN・Reddit 等）の項目はリンク先が外部サイトなので、
ソース名だけで判定すると「(はてブ)」のまま会員限定の記事に飛ばしてしまう。
リンク先のドメインがソース定義の「記事ドメイン」に一致する場合は、そのソースの
属性を優先する（記事ごとの判断ではなく、ドメインからの決定的な導出）。
ソース定義の無いサイトは、`references/link-languages.md` の一覧に載っていれば
その言語を使う（はてブ経由の英語サイトが「(はてブ)」と出て日本語に見えるのを防ぐ。#708）。
どちらにも無いサイトは、一覧が追いつかない（はてブ経由のドメインは毎回違う）ので、
`--probe-lang` を付けるとリンク先を開いて `<html lang>` と本文のかなで言語を決める（#726）。
付けないとき（CI）はネットワークを使わず、その項目は投稿元ソースの表記と
「・英語」を足した表記のどちらも通す（開かずには決められないため）。
リンク先を開くのはフィード外の記事ページの取得なので、記事ページ取得（fetch_article_context.py）と
同じ UA（製品トークン ha1f-news と連絡先 URL）で取り、同じ robots.txt の照合（製品トークンで、
名指しの拒否と `*` の両方）に従う。拒否されたページは「開けません」として WARN で通す（週次 audit 2026-12-06）。

使い方:
  python3 .claude/scripts/check_source_hints.py                    # 当日 (JST) の投稿
  python3 .claude/scripts/check_source_hints.py _posts/....md ...
  python3 .claude/scripts/check_source_hints.py --all              # 全投稿（棚卸し用）
  python3 .claude/scripts/check_source_hints.py --probe-lang _posts/....md  # 一覧に無いサイトを開いて言語を確かめる

終了コード 0 なら、検査した全項目の表記がソース定義と一致している。
番号付き項目に見えて ITEM_RE に一致しない行は検査から漏れるため、
`check_article_notes.py` と同じく警告として別途出力する（exit code には影響しない）。
"""
import functools
import gzip
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import parse_qsl, urlparse

JST = timezone(timedelta(hours=9))
SOURCES_DIR = Path(".claude/skills/curate-news/references/sources")
LINK_LANGUAGES = Path(".claude/skills/curate-news/references/link-languages.md")
# --probe-lang の UA と robots.txt の照合を借りる記事ページ取得スクリプトの置き場
ARTICLE_SCRIPTS = Path(".claude/skills/curate-news/scripts")
# 出力で使われてきた表示名のゆれ。正規の表示名はソース定義の「表示名」が正。
ALIASES = {
    "Hacker News": "HN",
    "はてなブックマーク": "はてブ",
    "Product Hunt": "PH",
    "日経新聞": "日経",
    "日本経済新聞": "日経",
    "MIT Technology Review": "MIT TR",
    "MIT Tech Review": "MIT TR",
    "Nature Machine Intelligence": "Nature",
    "Nature MI": "Nature",
}
# URL 部は check_article_notes.py と同じ形にし、ラベルは rest から取る。
# ラベルを必須にすると「ソース表記が丸ごと無い項目」が検査から漏れる。
ITEM_RE = re.compile(r"^\d+\. \[(?P<title>.*?)\]\((?P<url>[^)]*)\)(?P<rest>.*)$")
# ITEM_RE に一致しないが、番号付き/箇条書きリンク項目に見える行（検査漏れの検出用）
POSSIBLE_ITEM_RE = re.compile(r"^\s*(?:\d+[.)]|[-*])\s*\*{0,2}\[")
LABEL_RE = re.compile(r"\((?P<label>[^()]*)\)\s*$")
BR_RE = re.compile(r"(?i)<br\s*/?>")
DISPLAY_RE = re.compile(r"^## 表示名\s*\n+`(?P<name>[^`]+)`", re.M)
LANG_RE = re.compile(r"^- \*\*リンク先の言語\*\*:\s*(?P<v>.+)$", re.M)
ACCESS_RE = re.compile(r"^- \*\*購読\*\*:\s*(?P<v>.+)$", re.M)
DOMAIN_RE = re.compile(r"^- \*\*記事ドメイン\*\*:\s*(?P<v>.+)$", re.M)
JA_PATH_SEGMENTS = {"ja", "jp", "ja-jp", "ja_jp"}
LINK_LANG_RE = re.compile(r"^- `(?P<key>[^`]+)`:\s*(?P<lang>\S+)\s*$")
# 一覧に書ける言語（ソース定義の「リンク先の言語」と同じ語彙）
LANGUAGES = {"日本語", "英語"}
# --probe-lang が <html lang> から決める、日本語・英語以外の言語。英語が既定のアグリゲータ
# （HN 等）経由で一覧に無いサイトを開いたとき、これに当たれば「英語」の代わりに付ける
# （実測 2026-12-15: HN 経由の api-docs.deepseek.com/zh-cn を「HN・中国語」と書くと NG で
# 「HN・英語」に戻すしかなく、中国語のページに「英語」と出た）
OTHER_LANGUAGES = {"zh": "中国語", "ko": "韓国語"}
# --probe-lang の判定。<html lang> の主タグと、本文（script/style を除く）のかなの数を見る。
# 日本語のサイトでもテンプレートのまま lang="en" のことがあるので、かなが十分あれば
# lang より優先して日本語とする。英語のページが日本語を少し引用している程度では届かない数にする
HTML_LANG_RE = re.compile(r"<html\b[^>]*?\blang\s*=\s*[\"']?(?P<lang>[A-Za-z]+)", re.I)
META_CHARSET_RE = re.compile(rb"<meta[^>]+charset\s*=\s*[\"']?(?P<cs>[A-Za-z0-9_-]+)", re.I)
KANA_RE = re.compile(r"[\u3040-\u30ff]")
KANJI_RE = re.compile(r"[\u4e00-\u9fff]")
LATIN_RE = re.compile(r"[A-Za-z]")
KANA_JAPANESE = 50
LATIN_ENGLISH = 200
PROBE_BYTES = 600_000
PROBE_TIMEOUT = 10


def _labels(lang: str, access: str):
    """読者にとっての新情報だけを並べる（日本語・無料は既定なので何も付けない）"""
    labels = []
    if lang.strip() != "日本語":
        labels.append(lang.strip())
    if access.strip() != "無料":
        labels.append(access.strip())
    return labels


def source_tables():
    """({表示名: ラベル}, {記事ドメイン: (ラベル, 表示名)}) を返す"""
    by_name, by_domain = {}, {}
    paths = sorted(SOURCES_DIR.glob("*.md"))
    if not paths:
        # 相対パスなので、repo のルート以外から走らせると 0 件になる。空の表のまま
        # 進むと全項目が「定義と違う」になり、検査器の誤りが記事の誤りに見える
        print(f"NG {SOURCES_DIR}: ソース定義がありません（repo のルートで実行します）")
        return None, None
    for path in paths:
        text = path.read_text(encoding="utf-8")
        name = DISPLAY_RE.search(text)
        lang = LANG_RE.search(text)
        access = ACCESS_RE.search(text)
        domain = DOMAIN_RE.search(text)
        if not (name and lang and access and domain):
            print(f"NG {path}: 表示名 / 読者向け属性 が読み取れません")
            return None, None
        display = name.group("name").strip()
        if display in by_name:
            print(f"NG {path}: 表示名「{display}」が他のソースと重複しています")
            return None, None
        labels = _labels(lang.group("v"), access.group("v"))
        by_name[display] = labels
        for host in domain.group("v").split("/"):
            host = host.strip().lower()
            if host:
                by_domain[host] = (labels, display)
    return by_name, by_domain


def _host(url: str) -> str:
    """URL のホスト（www. を除く）"""
    host = urlparse(url).netloc.lower().split(":")[0]
    return host[4:] if host.startswith("www.") else host


def is_japanese_locale(url: str) -> bool:
    """URL が日本語版のページを指しているか（パスの区切りに ja / jp / ja-jp、または ?hl=ja 等）"""
    parsed = urlparse(url)
    if any(seg.lower() in JA_PATH_SEGMENTS for seg in parsed.path.split("/")):
        return True
    return any(k.lower() in ("hl", "lang", "locale") and v.lower().replace("_", "-").split("-")[0] == "ja"
               for k, v in parse_qsl(parsed.query))


def _host_matches(host: str, domain: str) -> bool:
    return host == domain or host.endswith("." + domain)


def link_languages(by_domain, path: Path = LINK_LANGUAGES):
    """{ドメイン: ラベル} を返す。ソース定義の無いサイトの言語の一覧 (#708)。

    載っているサイトは無料で読めるものとして扱い、言語だけをラベルにする。
    「## 一覧」節の箇条書きは全行が形どおりでないと NG にする（崩した行を黙って
    捨てると、そのサイトだけ検査から外れたまま気づけない）。
    """
    if not path.is_file():
        print(f"NG {path}: ファイルがありません")
        return None
    text = path.read_text(encoding="utf-8")
    section = re.split(r"^## 一覧\s*$", text, maxsplit=1, flags=re.M)
    if len(section) != 2:
        print(f"NG {path}: 「## 一覧」節がありません")
        return None
    table = {}
    for line in section[1].split("\n"):
        if not line.startswith("- "):
            continue
        m = LINK_LANG_RE.match(line)
        if not m:
            print(f"NG {path}: 形の崩れた行 「{line}」（`- `ドメイン`: 言語` の形で書きます）")
            return None
        domain, lang = m.group("key").strip().lower(), m.group("lang")
        if domain.startswith("www.") or "/" in domain:
            print(f"NG {path}: 「{domain}」はドメインだけを www. を付けずに書きます")
            return None
        if lang not in LANGUAGES:
            print(f"NG {path}: 「{domain}」の言語「{lang}」は {sorted(LANGUAGES)} のどれかで書きます")
            return None
        clash = [d for d in by_domain if _host_matches(domain, d)]
        if clash:
            print(f"NG {path}: 「{domain}」はソース定義の記事ドメイン「{clash[0]}」に"
                  "一致するので、ここに書いても効きません")
            return None
        table[domain] = _labels(lang, "無料")
    if not table:
        print(f"NG {path}: 一覧が読み取れません")
        return None
    return table


def detect_language(html: str):
    """ページの HTML から言語（"日本語" / "英語"）を決める。決められなければ None"""
    m = HTML_LANG_RE.search(html)
    lang = m.group("lang").lower() if m else None
    text = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", html)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    kana = len(KANA_RE.findall(text))
    if lang == "ja" or kana >= KANA_JAPANESE:
        return "日本語"
    if lang in OTHER_LANGUAGES and not kana:
        return OTHER_LANGUAGES[lang]
    if kana or KANJI_RE.search(text):
        # 英語の lang でも、かなや漢字が混ざるページは引用か日本語のページか決めきれない
        # （雛形のまま lang="en" で、JS で描く日本語アプリはタイトルの漢字しか見えない）
        return None
    if lang == "en":
        return "英語"
    if lang is None and len(LATIN_RE.findall(text)) >= LATIN_ENGLISH:
        return "英語"
    return None  # OTHER_LANGUAGES にも無い lang や、本文がほぼ無いページ


@functools.lru_cache(maxsize=None)
def _article_fetcher():
    """記事ページ取得スクリプト（USER_AGENT と _robots_allows を持つ）。読めなければ ImportError"""
    sys.path.insert(0, str(ARTICLE_SCRIPTS.resolve()))
    import fetch_article_context
    return fetch_article_context


# robots.txt が拒否したページは WebFetch などで開き直さない（取得の方針を検査の外で破らない）
ROBOTS_DENIED = "robots.txt がこの User-Agent の取得を許可していません"


def fetch_page(url: str) -> str:
    fetcher = _article_fetcher()
    if not fetcher._robots_allows(url):
        raise PermissionError(ROBOTS_DENIED)
    req = urllib.request.Request(url, headers={
        "User-Agent": fetcher.USER_AGENT,
        "Accept-Language": "ja,en;q=0.8",
    })
    with urllib.request.urlopen(req, timeout=PROBE_TIMEOUT) as res:
        raw = res.read(PROBE_BYTES)
        charset = res.headers.get_content_charset()
        if res.headers.get("Content-Encoding", "").lower() == "gzip":
            # 圧縮を求めていなくても gzip で返すサーバがある。途中で切った分は捨てる
            try:
                raw = gzip.decompress(raw)[:PROBE_BYTES]
            except (OSError, EOFError, gzip.BadGzipFile):
                pass
    if not charset:
        m = META_CHARSET_RE.search(raw[:4096])
        charset = m.group("cs").decode("ascii") if m else "utf-8"
    try:
        return raw.decode(charset, "replace")
    except LookupError:
        return raw.decode("utf-8", "replace")


def probe_languages(urls, fetch=None):
    """{URL: (言語 or None, 決められなかった理由 or None)} を返す"""
    def one(url):
        try:
            html = (fetch or fetch_page)(url)
        except Exception as e:  # 403・タイムアウト・TLS など、開けない理由は問わない
            return url, (None, f"開けません: {e}")
        lang = detect_language(html)
        return url, (lang, None if lang else "言語を決められません")
    with ThreadPoolExecutor(max_workers=8) as pool:
        return dict(pool.map(one, sorted(set(urls))))


def looks_japanese(url: str) -> bool:
    """開かなくても日本語と決められる URL（日本語版のページ・.jp のサイト）"""
    return is_japanese_locale(url) or _host(url).endswith(".jp")


def is_unlisted(url: str, by_domain, by_link) -> bool:
    """リンク先がソース定義の記事ドメインにも言語の一覧にも無いサイトか"""
    host = _host(url)
    return not any(_host_matches(host, d) for d in list(by_domain) + list(by_link or {}))


def items_of(post: Path):
    """投稿本文の記事項目を (見出し, URL, ソース表記) で返す。表記が無ければ None"""
    text = post.read_text(encoding="utf-8")
    body = text.split("---", 2)[2] if text.startswith("---") else text
    for line in body.split("\n"):
        m = ITEM_RE.match(line)
        if not m:
            continue
        head = BR_RE.split(m.group("rest"))[0].strip()
        label = LABEL_RE.search(head)
        yield m.group("title"), m.group("url"), (
            label.group("label").strip() if label else None)


def malformed_lines_of(post: Path):
    """ITEM_RE に一致しない、番号付き/箇条書きリンクに見える行を返す"""
    text = post.read_text(encoding="utf-8")
    body = text.split("---", 2)[2] if text.startswith("---") else text
    for line in body.split("\n"):
        if not ITEM_RE.match(line) and POSSIBLE_ITEM_RE.match(line):
            yield line


def resolve(url: str, name: str, by_name, by_domain, by_link=None):
    """その項目に付けるべきラベルを返す。

    リンク先がソース定義の記事ドメインならそのソースの属性、ソース定義の無い
    サイトでも言語の一覧 (by_link) に載っていればその言語、どちらでもなければ
    投稿元ソース自身の属性を使う。
    """
    host = _host(url)
    # 最長一致にして、サブドメインを持つ定義があっても決定的に選ばれるようにする
    for domain in sorted(by_domain, key=len, reverse=True):
        if _host_matches(host, domain):
            return by_domain[domain][0]
    # 一覧のサイトの日本語版のページ（claude.com/ja/…、…/docs/ja/…、?hl=ja）は
    # 日本語として扱う。英語が既定のアグリゲータ（HN 等）経由でも「英語」を付けない
    for domain in sorted(by_link or {}, key=len, reverse=True):
        if _host_matches(host, domain):
            return [] if is_japanese_locale(url) else by_link[domain]
    return by_name.get(name)


def expected_text(name: str, labels) -> str:
    return "・".join([name] + (["/".join(labels)] if labels else []))


def accepted_labels(url, name, by_name, by_domain, by_link, probed=None):
    """その項目に通すラベルの候補と、言語を決められなかった理由（決まったか対象外なら None）を返す。

    一覧に無いサイトで、投稿元ソースの表記が日本語（言語を付けない）の項目だけ、
    リンク先の言語で「・英語」が付くかが変わる。開いて決めた言語があればそれだけを通し、
    無ければ（CI・開けないページ）どちらも通す。
    """
    want = resolve(url, name, by_name, by_domain, by_link)
    if want is None or not is_unlisted(url, by_domain, by_link):
        return [want], None
    if "英語" in want:
        # 英語が既定の投稿元（HN 等）。開いて日本語・英語以外と分かったときだけその言語に替える。
        # 開いていない（CI）・開けないときは、既定の「英語」に加えて言語の差し替えも通す
        rest = [x for x in want if x != "英語"]
        if probed is None:
            return [want] + [[lang] + rest for lang in OTHER_LANGUAGES.values()], None
        lang = (probed.get(url) or (None, None))[0]
        if lang in OTHER_LANGUAGES.values():
            return [[lang] + rest], None
        return [want], None
    if any(x in LANGUAGES for x in want):
        return [want], None
    if looks_japanese(url):
        return [want], None
    english = ["英語"] + want
    if probed is None:
        return [want, english], None
    lang, reason = probed.get(url, (None, "開いていません"))
    if lang == "英語":
        return [english], None
    if lang == "日本語":
        return [want], None
    return [want, english], reason


def main(argv):
    by_name, by_domain = source_tables()
    if by_name is None:
        return 1
    by_link = link_languages(by_domain)
    if by_link is None:
        return 1

    if "--all" in argv:
        posts = sorted(Path("_posts").glob("*.md"))
    elif [a for a in argv if not a.startswith("--")]:
        posts = [Path(a) for a in argv if not a.startswith("--")]
    else:
        today = datetime.now(JST).strftime("%Y-%m-%d")
        posts = sorted(Path("_posts").glob(f"{today}-*.md"))
        if not posts:
            print(f"{today} の投稿がありません（_posts/{today}-*.md）", file=sys.stderr)
            return 1

    probed = None
    if "--probe-lang" in argv:
        urls = []
        for post in posts:
            if not post.is_file():
                continue
            for _title, url, label in items_of(post):
                name = ALIASES.get((label or "").split("・")[0].strip(), (label or "").split("・")[0].strip())
                if name in by_name and len(accepted_labels(url, name, by_name, by_domain, by_link)[0]) > 1:
                    urls.append(url)
        probed = probe_languages(urls)

    checked = failures = warned = 0
    for post in posts:
        if not post.is_file():
            print(f"NG {post}: ファイルがありません")
            failures += 1
            continue
        for title, url, label in items_of(post):
            checked += 1
            if label is None:
                print(f"NG {post.name}: ソース表記がありません （{title}）")
                failures += 1
                continue
            parts = [p.strip() for p in label.split("・")]
            name = ALIASES.get(parts[0], parts[0])
            if name not in by_name:
                print(f"NG {post.name}: 未知のソース名「{parts[0]}」 （{title}）")
                failures += 1
                continue
            got = [x.strip() for p in parts[1:] for x in p.split("/")]
            wants, unsure = accepted_labels(url, name, by_name, by_domain, by_link, probed)
            if got not in wants:
                should = " か ".join(f"「{expected_text(parts[0], w)}」" for w in wants)
                print(f"NG {post.name}: ソース表記が定義と違う "
                      f"（{title} — いま「{label}」/ あるべき{should}）")
                failures += 1
            elif unsure:
                warned += 1
                todo = ("開かずに表記のまま通す" if ROBOTS_DENIED in unsure
                        else "開いて英語なら「・英語」を付ける")
                print(f"WARN {post.name}: 一覧に無いサイトの言語を確かめられない"
                      f"（{unsure}）。{todo} （{title} — {url}）")
        for line in malformed_lines_of(post):
            warned += 1
            print(f"WARN {post.name}: 番号付き項目に見えるが検査できない行 「{line.strip()}」")

    print(f"検査 {checked} 件 / 不一致 {failures} 件 / 警告 {warned} 件"
          + (f" / リンク先を開いた {len(probed)} 件" if probed is not None else ""))
    return 1 if failures or checked == 0 else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
