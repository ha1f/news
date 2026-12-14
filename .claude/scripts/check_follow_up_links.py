#!/usr/bin/env python3
"""ビルド済みサイトの「続報（M/D掲載）」が、同じフィードのその日の日次ページへリンクしているか検証する (#559)。

読みどころ冒頭の `続報（M/D掲載）。` は、_layouts/post.html がビルド時に掲載日部分をリンクにする。
リンクが無い・別フィードや別の日を指す・404 になると、前回を読んでいない読者は元の出来事に戻れない。

検査すること:
  1. リンクの着地先が実在し、同じフィード（メインならメイン、プロファイルなら同じプロファイル）の日次ページである
  2. 着地先の日付が表記の M/D と一致し、このページより前で180日以内の直近の日付である（年またぎも正しい年に飛ぶ。
     _layouts/post.html が遡るのも180日まで）。リンクが別の <a> の中に入れ子になっていない
  3. リンクに着地点（`#article-N`、#712）が付いていれば、着地先のページにその記事（`id="article-N"`）が実在する。
     それ以外の `#…` は NG（_layouts/post.html が付けるのは front matter の follow_ups から作る #article-N だけ）。
     着地点の無いリンクはページの先頭に着く（前回の記事を特定できなかったとき・#712 より前の投稿）ので OK
  4. リンクの付いていない表記について、同じフィードにその日のページがあるなら NG（付け損ね）。
     無ければ文字のまま残るのが正しいので件数だけ報告する

前回が別のフィードにしか無いときの「続報（起業家 M/D掲載）」（#659）は、上の「同じフィード」を
名前のフィードに読み替えて同じ検査をする。表示名はメインが「メイン」、プロファイルは配信ページ
profiles/{name}.md の title（_layouts/post.html と同じ）。知らない名前は NG。
配信ページの title を変えると、過去の名前付きの表記はリンクでなくなり、ここで NG になる。

逆向きの導線「後日の続報: M/D」(#770) も照らし合わせる（check_later_links）。着地点付きの続報リンク
（後日のページの記事 k → 前回のページの記事 n）と、前回のページの記事 n にある「後日の続報」のリンク
（→ 後日のページの記事 k）は揃っているはず（同じ後日のページに続報が2本あれば、後日の続報は
先の1本だけを指す）。片方しか無ければ NG（_layouts/post.html の
逆引きが follow_ups や表記を読み損ねた）。

使い方:
  python3 .claude/scripts/check_follow_up_links.py [_site]
"""
import datetime
import re
import sys
from pathlib import Path

PAGE_RE = re.compile(r"(\d{4})/(\d{2})/(\d{2})/(news(?:-[\w-]+)?)\.html$")
# 表示名は空白・括弧を含まない（「ソフトウェアエンジニア」「メイン」など）
FEED_LABEL = r'(?:(?P<name>[^\s<>（）"]+) )?'
LINKED_RE = re.compile(r'続報（<a class="follow-up-link" href="(?P<href>[^"]+)">' + FEED_LABEL + r'(?P<m>\d{1,2})/(?P<d>\d{1,2})掲載</a>）')
# 見出しのリンク文字列の先頭（`">続報（`）にある表記は読みどころではないので数えない
BARE_RE = re.compile(r'(?<!">)続報（' + FEED_LABEL + r'(?P<m>\d{1,2})/(?P<d>\d{1,2})掲載）')
MAIN_FEED_NAME = "メイン"
FEED_PAGES_DIR = Path(__file__).resolve().parents[2] / "profiles"
TITLE_RE = re.compile(r'^title:\s*"?(.+?)"?\s*$', re.M)
PROFILE_RE = re.compile(r'^profile:\s*"?([\w-]+)"?\s*$', re.M)
ANCHOR_RE = re.compile(r"^article-\d+$")
# 検査するのは本文だけ。meta description や JSON-LD に入った抜粋はリンクにできない場所なので外す
BODY_RE = re.compile(r'itemprop="articleBody">(.*?)</article>', re.S)
ITEM_RE = re.compile(r'<li id="(article-\d+)">(.*?)(?=<li id="article-\d+">|</ol>|</ul>|$)', re.S)
LATER_RE = re.compile(r'<a class="follow-up-later-link" href="(?P<href>[^"]+)">')


MAX_AGE = datetime.timedelta(days=180)


def page_key(path):
    """'.../YYYY/MM/DD/news-xxx.html' → (date, フィード名)。日次ページでなければ None"""
    m = PAGE_RE.search(str(path).replace("\\", "/"))
    if not m:
        return None
    return datetime.date(int(m[1]), int(m[2]), int(m[3])), m[4]


def feed_names(pages_dir=FEED_PAGES_DIR):
    """表示名 → フィード名（`news` / `news-{profile}`）。配信ページの front matter から作る"""
    names = {MAIN_FEED_NAME: "news"}
    for path in sorted(Path(pages_dir).glob("*.md")):
        text = path.read_text(encoding="utf-8")
        if "layout: profile" not in text:
            continue
        title, profile = TITLE_RE.search(text), PROFILE_RE.search(text)
        if title and profile:
            names[title[1]] = f"news-{profile[1]}"
    return names


def nearest_prior(page_date, month, day):
    """page_date より前で最も近い month/day の日付。MAX_AGE より古ければ None"""
    try:
        cand = datetime.date(page_date.year, month, day)
    except ValueError:
        cand = None
    if cand is None or cand >= page_date:
        try:
            cand = datetime.date(page_date.year - 1, month, day)
        except ValueError:
            return None
    return cand if page_date - cand <= MAX_AGE else None


def check(site, names=None):
    site = Path(site)
    names = feed_names() if names is None else names
    pages = {}
    for path in site.glob("[0-9][0-9][0-9][0-9]/*/*/news*.html"):
        key = page_key(path.relative_to(site))
        if key:
            pages[key] = path
    errors, linked, unlinked = [], 0, 0
    anchored = 0
    ids = {}  # 着地先のページ → そのページの id の集合（読むのは着地点付きのリンクがあるページだけ）
    bare_errors = 0  # 文字のまま残った表記のうち NG にしたもの（件数の表示から引く）
    for (page_date, feed), path in sorted(pages.items()):
        rel = path.relative_to(site)
        body = BODY_RE.search(path.read_text(encoding="utf-8"))
        text = body[1] if body else ""
        for m in LINKED_RE.finditer(text):
            linked += 1
            href, _, fragment = m["href"].partition("#")
            target = page_key(href)
            label = f'{m["name"] + " " if m["name"] else ""}{m["m"]}/{m["d"]}'
            want_feed = names.get(m["name"]) if m["name"] else feed
            if want_feed is None:
                errors.append(f"{rel}: 続報（{label}掲載）のフィード名が配信ページの表示名に無い")
                continue
            if target is None:
                errors.append(f"{rel}: 続報（{label}掲載）のリンク先が日次ページでない: {m['href']}")
                continue
            t_date, t_feed = target
            if t_feed != want_feed:
                errors.append(f"{rel}: 続報（{label}掲載）が{'書かれたフィードと' if m['name'] else ''}別フィードを指す: {m['href']}")
            if (t_date.month, t_date.day) != (int(m["m"]), int(m["d"])):
                errors.append(f"{rel}: 続報（{label}掲載）が別の日を指す: {m['href']}")
            if t_date != nearest_prior(page_date, int(m["m"]), int(m["d"])):
                errors.append(f"{rel}: 続報（{label}掲載）がこのページより前の直近180日の日付でない: {m['href']}")
            before = text[:m.start()]
            if before.rfind("<a ") > before.rfind("</a>"):
                errors.append(f"{rel}: 続報（{label}掲載）のリンクが別の <a> の中に入れ子になっている")
            if target not in pages:
                errors.append(f"{rel}: 続報（{label}掲載）のリンク先が存在しない: {m['href']}")
            elif fragment:
                anchored += 1
                if target not in ids:
                    ids[target] = set(re.findall(r'\bid="([^"]+)"', pages[target].read_text(encoding="utf-8")))
                if not ANCHOR_RE.match(fragment):
                    errors.append(f"{rel}: 続報（{label}掲載）の着地点が記事（#article-N）でない: {m['href']}")
                elif fragment not in ids[target]:
                    errors.append(f"{rel}: 続報（{label}掲載）の着地点の記事がリンク先のページに無い: {m['href']}")
        for m in BARE_RE.finditer(text):
            unlinked += 1
            label = f'{m["name"] + " " if m["name"] else ""}{m["m"]}/{m["d"]}'
            want_feed = names.get(m["name"]) if m["name"] else feed
            if want_feed is None:
                errors.append(f"{rel}: 続報（{label}掲載）のフィード名が配信ページの表示名に無い")
                bare_errors += 1
                continue
            prior = nearest_prior(page_date, int(m["m"]), int(m["d"]))
            if prior and (prior, want_feed) in pages:
                where = "そのフィード" if m["name"] else "同じフィード"
                errors.append(f'{rel}: 続報（{label}掲載）にリンクが無い（{where}の {prior} は実在する）')
                bare_errors += 1
    return errors, linked, unlinked - bare_errors, anchored


def _items(path):
    """日次ページの記事 id → その記事の HTML"""
    body = BODY_RE.search(path.read_text(encoding="utf-8"))
    return dict(ITEM_RE.findall(body[1] if body else ""))


def _target(href):
    """'/news/YYYY/MM/DD/news.html#article-N' → ((date, フィード名), 'article-N')。形が違えば None"""
    page, _, fragment = href.partition("#")
    key = page_key(page)
    return (key, fragment) if key and ANCHOR_RE.match(fragment) else None


def check_later_links(site):
    """着地点付きの続報リンクと「後日の続報」(#770) が1対1で揃っているか。(errors, 後日の続報の件数)"""
    site = Path(site)
    pages = {}
    for path in site.glob("[0-9][0-9][0-9][0-9]/*/*/news*.html"):
        key = page_key(path.relative_to(site))
        if key:
            pages[key] = path
    forward, backward = set(), set()  # (後日のページ, 記事 k, 前回のページ, 記事 n)
    errors = []
    for key, path in sorted(pages.items()):
        rel = path.relative_to(site)
        for art, html in _items(path).items():
            m = LINKED_RE.search(html)
            if m:
                t = _target(m["href"])
                if t:
                    forward.add((key, art, t[0], t[1]))
            for later in LATER_RE.finditer(html):
                t = _target(later["href"])
                if t is None:
                    errors.append(f"{rel}#{art}: 後日の続報のリンク先が記事（日次ページ#article-N）でない: {later['href']}")
                    continue
                backward.add((t[0], t[1], key, art))

    def name(key, art):
        return f"{pages[key].relative_to(site) if key in pages else key}#{art}"

    # 同じ後日のページに続報が2本あると、後日の続報は日付を1つにして先の記事に着かせる。
    # 前向きのリンクは、同じ後日のページへの後日の続報があれば揃っているとみなす
    backward_pages = {(src, dst, dart) for src, _, dst, dart in backward}
    for src, sart, dst, dart in sorted(forward):
        if (src, dst, dart) not in backward_pages and dst in pages:
            errors.append(f"{name(dst, dart)}: {name(src, sart)} から続報として指されているのに「後日の続報」が無い")
    for src, sart, dst, dart in sorted(backward - forward):
        errors.append(f"{name(dst, dart)}: 「後日の続報」の {name(src, sart)} はここを指す着地点付きの続報リンクを持たない")
    return errors, len(backward)


def main():
    site = sys.argv[1] if len(sys.argv) > 1 else "_site"
    errors, linked, unlinked, anchored = check(site)
    later_errors, later = check_later_links(site)
    errors += later_errors
    for e in errors:
        print("NG", e)
    print(f"リンク {linked} 件（うち前回の記事の着地点付き {anchored} 件） / 指すフィードに掲載日のページが無く文字のまま {unlinked} 件 / 後日の続報 {later} 件 / 失敗 {len(errors)} 件")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
