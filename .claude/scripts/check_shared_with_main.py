#!/usr/bin/env python3
"""職種フィードの投稿で、同じ日のメインと同じ出来事を別の URL で載せた項目を洗い出す (#742)。

記事ページの「メインにも掲載」の印と「N件はこのプロファイルだけの記事です」の数は、
URL の一致に加えて front matter の `shared_with_main: {この投稿の記事番号: メインの記事番号}` で決まる
（`_layouts/post.html`）。URL の一致は JS が拾うので、front matter に書くのは URL が違う組だけ。
同じ出来事かどうかは語の重なりでは決められない（同じ社名・同じ技術語だけが重なる別の話が多い）ので、
ここでは候補を出し、判断はモデルに残す。

出すもの:
  - 要判断: メインと URL が一致せず `shared_with_main` にも無い項目のうち、同じ日のメインの項目と
    固有名の重なりの点数（`check_topic_repeats.py` と同じ語の取り出しと珍しさ）が MIN_SCORE 以上のもの。
    候補は点数順に MAX_CANDIDATES 件
  - NG: `shared_with_main` の形の崩れ、範囲外の番号（この投稿・メインの記事数を超える）、
    固有名が1語も重ならない組、同じ日のメインが無い、番号付きの行の数と照合できた項目の数の
    食い違い（http で始まらないリンクの項目などがあると、ここでの番号が記事ページの
    `#article-N` とずれる）
  - 要確認: 書かれた組のうち、点数が MIN_SCORE 未満か、書かれたメインの番号がその項目の最高点の
    候補でないもの。項目を削ったり並べ替えたりした後の番号の付け直し漏れは、ずれた先の記事とも
    固有名が少し重なって 0 点にならないことが多い（backfill の組を1つずらすと 28 組中 9 組が 1.5〜12.4 点）
    ので、NG だけでは拾えない。表記揺れで点数が低いだけの正しい組（11/25 の ITmedia）も出る
  - 確認: 書かれた組をそのまま並べる（同じ出来事か目で確かめられるように）

閾値は 2026-11-07〜12-07 の職種フィード 124 投稿で測った: MIN_SCORE 6 で要判断は 75 項目
（1投稿あたり約 0.6）、うち同じ出来事と判断して backfill したのは 27。8 にすると 12/06 のエンジニア版・
研究者版の1本目（共同声明。点数 7.6・6.2）を落とす。拾えないもの: 表記の揃っていない固有名だけが
重なる組（11/25 の「ITmedia」と「アイティメディア」は点数 5.5。backfill は目で見つけて足した）。

使い方:
  python3 .claude/scripts/check_shared_with_main.py _posts/2026-12-06-*.md

メインの投稿（`*-news.md`）は渡しても対象外。終了コード 0 なら判断の要る項目なし、
1 なら要判断か NG がある（別の出来事と判断した要判断は残してよい）、2 なら入力の誤り。
"""
from __future__ import annotations

import math
import re
import sys
from collections import Counter
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_topic_repeats import IDF_DAYS, ITEM_RE, Archive, items, parse_name  # noqa: E402

MIN_SCORE = 6.0
MAX_CANDIDATES = 2
MAIN_FEED = "news.md"

SHARED_RE = re.compile(r"^shared_with_main:(?P<rest>.*)$", re.M)
# コロンの後の空白は必須。`1:3` は YAML 1.1（Jekyll の Psych）では60進数と読まれる（follow_ups と同じ）
PAIR_RE = re.compile(r"^\s*(\d+):\s+(\d+)\s*$")


def parse_shared(text: str) -> tuple[dict[int, int], str | None]:
    """front matter の `shared_with_main: {1: 1, 5: 9}` を {この投稿の番号: メインの番号} にする。(値, 形の誤り)"""
    head = text.split("\n---", 1)[0] if text.startswith("---") else ""
    m = SHARED_RE.search(head)
    if not m:
        return {}, None
    rest = m["rest"].strip()
    if not (rest.startswith("{") and rest.endswith("}")):
        return {}, "shared_with_main はフロー形式（`shared_with_main: {1: 1, 5: 9}`）で書く"
    out: dict[int, int] = {}
    for pair in filter(None, (p.strip() for p in rest[1:-1].split(","))):
        pm = PAIR_RE.match(pair)
        if not pm or int(pm[1]) < 1 or int(pm[2]) < 1:
            return {}, f"shared_with_main は「この投稿の記事番号: メインの記事番号」（1始まりの整数・コロンの後に空白）で書く: {pair}"
        if int(pm[1]) in out:
            return {}, f"shared_with_main の記事番号 {pm[1]} が重複している"
        out[int(pm[1])] = int(pm[2])
    return out, None


NUMBERED_RE = re.compile(r"^\d+\.\s", re.M)


def urls(text: str) -> list[str]:
    return [m.group(2) for m in ITEM_RE.finditer(text)]


def check(post: Path, archive: Archive):
    """(要判断, NG, 確認) を返す。

    要判断は (番号, 項目, [(メインの番号, メインの項目, 点数), ...])、NG は説明の文字列、
    確認は (番号, 項目, メインの番号, メインの項目, 点数, 要確認の理由 or None)。
    """
    parsed = parse_name(post.name)
    if parsed is None:
        raise ValueError(f"ファイル名が YYYY-MM-DD-news*.md ではありません（{post.name}）")
    day, feed = parsed
    if feed == MAIN_FEED:
        return [], [], []
    text = post.read_text(encoding="utf-8")
    shared, err = parse_shared(text)
    if err:
        return [], [err], []
    main_path = post.parent / f"{day.isoformat()}-{MAIN_FEED}"
    if not main_path.is_file():
        return [], ([f"同じ日のメイン（{main_path.name}）が無いのに shared_with_main がある"] if shared else []), []
    main_text = main_path.read_text(encoding="utf-8")
    main_items = items(main_text)
    main_urls = set(urls(main_text))
    own_items = items(text)
    own_urls = urls(text)
    body = text.split("\n---", 1)[1] if text.startswith("---") and "\n---" in text else text
    main_body = main_text.split("\n---", 1)[1] if main_text.startswith("---") and "\n---" in main_text else main_text
    for label, b, its in (("この投稿", body, own_items), ("メイン", main_body, main_items)):
        if len(NUMBERED_RE.findall(b)) != len(its):
            return [], [f"{label}の番号付きの行 {len(NUMBERED_RE.findall(b))} 本のうち、照合できた項目は {len(its)} 本（番号が記事ページとずれる）"], []

    # 珍しさは当日を含む直近 IDF_DAYS 日の全フィードで測る（メインと同じ日の語の重なりを見るため当日も入れる）
    corpus = [it for _, it in archive.between(day - timedelta(days=IDF_DAYS), day + timedelta(days=1))]
    df = Counter(t for it in corpus for t in it["terms"])
    n = len(corpus)

    def score(a: dict, b: dict) -> float:
        return sum(math.log(n / df[t]) for t in a["terms"] & b["terms"] if df[t])

    pending, errors, listed = [], [], []
    for i, j in sorted(shared.items()):
        if i > len(own_items):
            errors.append(f"shared_with_main の {i}: {j} がこの投稿の記事（1〜{len(own_items)} 本目）の範囲外")
            continue
        if j > len(main_items):
            errors.append(f"shared_with_main の {i}: {j} がメインの記事（1〜{len(main_items)} 本目）の範囲外")
            continue
        sc = score(own_items[i - 1], main_items[j - 1])
        if sc == 0:
            errors.append(
                f"shared_with_main の {i}: {j} は固有名が1語も重ならない（番号の付け直し漏れ?）"
                f"「{own_items[i - 1]['title']}」/ メイン「{main_items[j - 1]['title']}」"
            )
            continue
        best = max(range(1, len(main_items) + 1), key=lambda k: (score(own_items[i - 1], main_items[k - 1]), -k))
        why = None
        if best != j:
            why = f"この項目の最高点の候補はメイン {best}本目「{main_items[best - 1]['title']}」"
        elif sc < MIN_SCORE:
            why = f"点数が {MIN_SCORE:g} 未満"
        listed.append((i, own_items[i - 1], j, main_items[j - 1], sc, why))
    for i, it in enumerate(own_items, 1):
        if i in shared or (i <= len(own_urls) and own_urls[i - 1] in main_urls):
            continue
        cands = sorted(((score(it, m), j, m) for j, m in enumerate(main_items, 1)), key=lambda h: (-h[0], h[1]))
        cands = [(j, m, sc) for sc, j, m in cands[:MAX_CANDIDATES] if sc >= MIN_SCORE]
        if cands:
            pending.append((i, it, cands))
    return pending, errors, listed


def main(argv: list[str]) -> int:
    posts = [Path(a) for a in argv if not a.startswith("--")]
    if not posts:
        print("使い方: check_shared_with_main.py _posts/YYYY-MM-DD-*.md", file=sys.stderr)
        return 2
    archives: dict[Path, Archive] = {}
    pend = ng = bad = 0
    for post in posts:
        if not post.is_file():
            print(f"NG {post}: ファイルがありません")
            bad += 1
            continue
        archive = archives.setdefault(post.parent, Archive(post.parent))
        try:
            pending, errors, listed = check(post, archive)
        except ValueError as e:
            print(f"NG {post}: {e}")
            bad += 1
            continue
        for i, it, j, m, sc, why in listed:
            head = "要確認 メインと同じ出来事" if why else "メインと同じ出来事"
            print(f"{head} {post.name}:{it['line']} {i}本目「{it['title']}」→ メイン {j}本目「{m['title']}」（点数 {sc:.1f}）")
            if why:
                pend += 1
                print(f"  {why}。番号の付け直し漏れでないか確かめる（正しい組なら残してよい）")
        for e in errors:
            ng += 1
            print(f"NG {post.name}: {e}")
        for i, it, cands in pending:
            pend += 1
            print(f"要判断 {post.name}:{it['line']} {i}本目「{it['title']}」")
            print(f"  この投稿: {it['note']}")
            for j, m, sc in cands:
                print(f"  メイン {j}本目（点数 {sc:.1f}）: 「{m['title']}」 {m['note']}")
    print(f"検査 {len(posts) - bad} 件 / 要判断・要確認 {pend} 項目 / NG {ng} 件 / 検査できなかった {bad} 件")
    if bad:
        return 2
    return 1 if pend or ng else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
