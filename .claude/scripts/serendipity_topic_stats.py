#!/usr/bin/env python3
"""職種フィードの「興味の外」の枠が、そのフィードの掲げるトピックとどれだけ重なるかを数える (#718)。

配信ページ `profiles/<名前>.md` の `topics` は /profiles/ のカードとプロファイルページに
「このフィードが扱うトピック」として出る。一方、日次ページの `serendipity`（#619）に入った
記事には「興味の外から、視野を広げる1本」の印が付く。看板の先頭のトピック（`topics[0]`）の
記事に毎日のように「興味の外」の印が付くと、読者にはフィードの趣旨と印が食い違って見える
（#718: 研究者フィードの 11/05〜11/29 で、印の付いた 38 本中 26 本が「科学」。数えるのは
印が表示された回数で、同じ記事が2日続けて枠に入れば2本と数える。issue の 25 本は
11/11・11/12 の同じ記事を1本と数えた値）。

記事単位のトピック（`article_tags`）は9語の粗い分類なので、「社会」「AI」のような広い語が
興味の外の記事にも付くのは避けられない。そのため看板の先頭と重なる本数（食い違いの指標）、
`topics` の語ごとの内訳、`topics` のどれかと重なる本数（参考）を分けて出す。

使い方:
  python3 .claude/scripts/serendipity_topic_stats.py --since 2026-11-05
  python3 .claude/scripts/serendipity_topic_stats.py --since 2026-11-30 --profile researcher --list

`--list` は看板の先頭と重なった記事を日付・番号・見出しで並べる。
集計なので終了コードは入力を読めたかだけを表す（重なりがあっても 0）。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_article_tags import FRONT_RE, SERENDIPITY_FLOW_RE, SERENDIPITY_RE, parse, split_list  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
TOPICS_RE = re.compile(r"^topics:\s*\[(?P<body>[^\]]*)\]\s*$", re.M)
HEADLINE_RE = re.compile(r"^ {0,3}\d+\.\s+\[(?P<title>[^\]]*)\]", re.M)
POST_NAME_RE = re.compile(r"^(?P<date>\d{4}-\d{2}-\d{2})-news-(?P<profile>[a-z0-9-]+)\.md$")


def read_topics(text: str) -> list[str]:
    fm = FRONT_RE.match(text)
    m = TOPICS_RE.search(fm.group("front")) if fm else None
    return split_list(m.group("body")) if m else []


def read_serendipity(text: str) -> list[int]:
    fm = FRONT_RE.match(text)
    m = SERENDIPITY_RE.search(fm.group("front")) if fm else None
    flow = SERENDIPITY_FLOW_RE.match(m.group("rest")) if m else None
    if not flow:
        return []
    return [int(t) for t in split_list(flow.group("body")) if t.isascii() and t.isdigit()]


def picks(text: str):
    """日次ページ1本の興味の外の枠を (番号, トピック, 見出し) で返す（純関数）"""
    try:
        parsed = parse(text)
    except ValueError:
        return []  # 書式崩れは check_article_tags.py が落とす。集計は止めない
    if not parsed or parsed[1] is None:
        return []
    article_tags = parsed[1]
    titles = HEADLINE_RE.findall(FRONT_RE.match(text).group("body"))
    out = []
    for n in read_serendipity(text):
        if 1 <= n <= len(article_tags):
            out.append((n, article_tags[n - 1], titles[n - 1] if n <= len(titles) else ""))
    return out


def summarize(topics: list[str], days: list[tuple[str, list]]):
    """days は (日付, picks の結果) のリスト。集計の dict を返す（純関数）"""
    head = topics[0] if topics else None
    total = in_topics = in_head = 0
    head_days = set()
    head_items = []
    per_topic = {t: 0 for t in topics}
    for date, items in days:
        for n, tags, title in items:
            total += 1
            for t in tags:
                if t in per_topic:
                    per_topic[t] += 1
            if set(tags) & set(topics):
                in_topics += 1
            if head in tags:
                in_head += 1
                head_days.add(date)
                head_items.append((date, n, tags, title))
    return {"head": head, "days": len(days), "picks": total, "in_topics": in_topics,
            "in_head": in_head, "head_days": len(head_days), "head_items": head_items,
            "per_topic": per_topic}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--since", required=True, help="この日付 (YYYY-MM-DD) 以降の日次ページを数える")
    ap.add_argument("--until", help="この日付まで（含む）。省略時は最新まで")
    ap.add_argument("--profile", action="append", help="職種名（複数可）。省略時は profiles/*.md の全部")
    ap.add_argument("--list", action="store_true", help="看板の先頭と重なった記事を並べる")
    ap.add_argument("--root", default=str(ROOT), help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    root = Path(args.root)

    pages = {p.stem: p for p in sorted((root / "profiles").glob("*.md")) if p.stem != "index"}
    names = args.profile or list(pages)
    for name in names:
        if name not in pages:
            print(f"profiles/{name}.md が無い", file=sys.stderr)
            return 2
        topics = read_topics(pages[name].read_text(encoding="utf-8"))
        days = []
        for post in sorted((root / "_posts").glob(f"*-news-{name}.md")):
            m = POST_NAME_RE.match(post.name)
            if not m or m.group("profile") != name:
                continue
            date = m.group("date")
            if date < args.since or (args.until and date > args.until):
                continue
            days.append((date, picks(post.read_text(encoding="utf-8"))))
        s = summarize(topics, days)
        print(f"{name}: topics={topics} 日数 {s['days']} / 興味の外の枠 {s['picks']} 本"
              f" / 看板の先頭「{s['head']}」と重なる {s['in_head']} 本（{s['head_days']} 日）"
              f" / topics のどれかと重なる {s['in_topics']} 本（参考）")
        print("  topics の語ごと: " + " / ".join(f"{t} {c}" for t, c in s["per_topic"].items()))
        if args.list:
            for date, n, tags, title in s["head_items"]:
                print(f"  {date} {n}本目 {tags} {title}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
