#!/usr/bin/env python3
"""職種フィードの「興味の外」の枠に、そのフィードの看板のトピックの記事が入っていないか検査する (#718)。

配信ページ `profiles/<名前>.md` の `topics` の先頭（看板のトピック。研究者なら「科学」）は、
/profiles/ のカードとプロファイルページに「このフィードが扱うトピック」として出る。
日次ページで `serendipity` に入った記事には「興味の外から、視野を広げる1本」の印が付くので、
`article_tags` に看板のトピックを持つ記事が枠に入ると、読者には「科学のフィードが科学の記事を
興味の外と呼んでいる」ように見える。

関心ファイル（curate-news の `profiles/<名前>.md`）の書き方では防げなかった。#720 で研究者の
関心に「科学の研究成果全般」を足した後も、11/30〜12/07 の8日で枠12本中6本が「科学」だった。
記事単位のトピックは9語の粗い分類で、「科学」には考古学・自然史・エネルギー分析・写真
コンテストまで入るため、関心をどう書いても看板の語のほうが広い。読者が見るのは関心ファイル
ではなく看板とタグなので、枠の側で看板のトピックの記事を外す。

数えるのは看板の先頭の1語だけ（2語目以降の「AI」「社会」のような広い語まで外すと、
起業家フィードは枠10本中9本が当たり、興味の外の記事を混ぜる仕組みが成り立たない）。
メインフィード（profile の無い投稿）は配信ページに topics が無いので対象外。

使い方:
  python3 .claude/scripts/check_serendipity_topic.py _posts/2026-12-07-*.md

終了コード 0 なら、検査した全投稿で枠に看板のトピックの記事が無い。NG 行は
`NG <ファイル>: <番号>本目は看板のトピック「科学」の記事なので興味の外の枠から外す: <見出し>` の形。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from serendipity_topic_stats import POST_NAME_RE, picks, read_topics  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def violations(text: str, head: str | None):
    """投稿1本の枠のうち看板のトピックを持つものを (番号, 見出し) で返す（純関数）"""
    if not head:
        return []
    # article_tags の書式崩れや欠落は picks が [] を返して素通しする（check_article_tags.py が先に落とす）
    return [(n, title) for n, tags, title in picks(text) if head in tags]


def main(argv=None, root: Path = ROOT):
    paths = [Path(p) for p in (sys.argv[1:] if argv is None else argv)]
    if not paths:
        print("使い方: check_serendipity_topic.py _posts/YYYY-MM-DD-*.md", file=sys.stderr)
        return 2
    ng = 0
    for path in paths:
        m = POST_NAME_RE.match(path.name)
        if not m:
            continue  # メインフィード（*-news.md）は対象外
        if not path.exists():
            print(f"{path} が無い", file=sys.stderr)
            return 2
        page = root / "profiles" / f"{m.group('profile')}.md"
        if not page.exists():
            print(f"WARN {path}: 配信ページ {page.relative_to(root)} が無いので検査しない")
            continue
        topics = read_topics(page.read_text(encoding="utf-8"))
        head = topics[0] if topics else None
        for n, title in violations(path.read_text(encoding="utf-8"), head):
            ng += 1
            print(f"NG {path}: {n}本目は看板のトピック「{head}」の記事なので興味の外の枠から外す: {title}")
    print(f"看板のトピックと重なる興味の外の枠: {ng} 本")
    return 1 if ng else 0


if __name__ == "__main__":
    sys.exit(main())
