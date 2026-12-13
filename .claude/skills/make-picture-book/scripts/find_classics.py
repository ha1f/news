#!/usr/bin/env python3
"""make-picture-book: 世界の名作カタログ（179 冊）を型・技法・年齢で引く。

使い方:
  python3 find_classics.py --structure 累積 --age 3
  python3 find_classics.py --tag めくりで明かす --tag リフレイン
  python3 find_classics.py --region 英語圏 --tag 読者だけが知っている
  python3 find_classics.py --query ぐりとぐら
  python3 find_classics.py --list-tags          # 型と技法の語彙を出す

手本を引くのは、その型や技法が本の中でどう働いているかを確かめるため。
設定・名前・台詞・見た目の仕掛けは借りない。タグは要約と知識から付けたもので
ページごとには確かめていないので、効き方は本そのもの（日本語版の書誌は ja_edition）で確かめる。
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import (STRUCTURE_TYPES, TECHNIQUE_TAGS, band_for_age, display_title,
                     extra_structures, filter_catalog, load_axes, load_catalog)


def parse_args(argv):
    p = argparse.ArgumentParser(description="名作カタログを引く")
    p.add_argument("--age", type=float, help="対象年齢（歳）。年齢帯に合う本だけ出す")
    p.add_argument("--structure", choices=STRUCTURE_TYPES + extra_structures(load_axes()))
    p.add_argument("--tag", action="append", default=[], choices=TECHNIQUE_TAGS)
    p.add_argument("--region", choices=["日本", "英語圏", "非英語圏"])
    p.add_argument("--query", help="書名・作者の一部")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--json", action="store_true")
    p.add_argument("--list-tags", action="store_true")
    return p.parse_args(argv)


def main(argv):
    args = parse_args(argv)
    if args.list_tags:
        print("構成の型: " + " / ".join(STRUCTURE_TYPES + extra_structures(load_axes())))
        print("技法: " + " / ".join(TECHNIQUE_TAGS))
        return 0
    catalog_ages = None
    if args.age is not None:
        catalog_ages = band_for_age(args.age, load_axes()["bands"])["catalog"]
    rows = filter_catalog(load_catalog(), catalog_ages, args.structure, args.tag, args.region, args.query)
    rows.sort(key=lambda r: (r["year_first"], r["title_original"]))
    shown = rows[:args.limit]
    if args.json:
        print(json.dumps([{k: v for k, v in r.items() if k != "tags"} for r in shown],
                         ensure_ascii=False, indent=2))
        return 0
    print(f"{len(rows)} 冊（表示 {len(shown)}）")
    print("| 書名 | 作者 | 年 | 地域 | 年齢 | 型 | 技法 | 日本語版 |")
    print("|---|---|---|---|---|---|---|---|")
    for r in shown:
        print(f"| {display_title(r)} | {r['author']} | {r['year_first']} | {r['region']} | {r['age_band']} | "
              f"{r['structure_type']} | {r['techniques']} | {r['ja_edition']} |")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
