#!/usr/bin/env python3
"""投稿の先頭3本に、会員限定の記事が2本以上入っていないか検査する (#731)。

トップページは日付ごとに先頭3本だけを見せて残りを畳むので、先頭3本は無料で読む
読者が最初に開く見出しになる。並び順の規約（curate-news SKILL.md「記事の並び順」）
は「1本目は最もインパクトのある記事」で、日経の経済ニュースが上位に来やすい。
その結果、フィード全体では約2割の会員限定が、先頭3本では4割近くを占めていた
（メインフィード 11/03〜12/02: 全体 66/320 本、先頭3本 35/90 枠）。

規約は「先頭3本の会員限定は1本まで」。その日いちばん大きいニュースが会員限定なら
1本目に置いてよいが、先頭3本の残りの会員限定は4本目より後ろに回す。

数えるのはソース表記の属性が `会員限定` のものだけで、`一部会員限定`（Nature 等、
記事によっては無料で読める）は数えない。

使い方:
  python3 .claude/scripts/check_lead_paywall.py                 # 当日 (JST) の投稿
  python3 .claude/scripts/check_lead_paywall.py _posts/....md ...
  python3 .claude/scripts/check_lead_paywall.py --summary $(ls _posts/*-news.md | tail -7)   # 集計だけ（NG を出さない）

終了コード 0 なら、検査した全投稿で先頭3本の会員限定が1本以下（`--summary` でも
ファイルが無ければ 1）。最後に「先頭3本の会員限定 X/Y 枠、全体 A/B 本、先頭3本の
トピック 平均 N 種」を出す（#731 の受け入れ条件の確認用。トピックは front matter の
`article_tags` の先頭3行の異なり数で、#386 の話題の幅を見る）。

集計は直近の投稿に絞る。#327 より前（2026-09 中旬まで）の投稿はソース表記に購読の
属性が無く（`(日経新聞)` 等）、会員限定を少なく数える。
"""
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_source_hints import items_of  # noqa: E402

JST = timezone(timedelta(hours=9))
LEAD = 3
MAX_PAYWALLED_IN_LEAD = 1
TAG_ROW_RE = re.compile(r"^\s+-\s*\[(?P<tags>[^\]]*)\]\s*$")


def is_paywalled(label) -> bool:
    """ソース表記（`日経・会員限定` 等）の属性が会員限定か。一部会員限定は含めない"""
    if not label or "・" not in label:
        return False
    attrs = label.split("・", 1)[1].split("/")
    return "会員限定" in attrs


def flags_of(post: Path):
    """記事項目ごとの会員限定フラグを並び順で返す"""
    return [is_paywalled(label) for _, _, label in items_of(post)]


def lead_topics(post: Path):
    """front matter `article_tags` の先頭3行に出るトピックの集合"""
    text = post.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return set()
    rows, inside = [], False
    for line in text.split("---", 2)[1].split("\n"):
        if line.startswith("article_tags:"):
            inside = True
            continue
        if inside:
            m = TAG_ROW_RE.match(line)
            if not m:
                break
            rows.append(m.group("tags"))
    return {t.strip() for row in rows[:LEAD] for t in row.split(",") if t.strip()}


def main(argv):
    unknown = [a for a in argv if a.startswith("--") and a != "--summary"]
    if unknown:
        print(f"不明なオプション: {' '.join(unknown)}", file=sys.stderr)
        return 2
    summary_only = "--summary" in argv
    args = [a for a in argv if not a.startswith("--")]
    if args:
        posts = [Path(a) for a in args]
    else:
        today = datetime.now(JST).strftime("%Y-%m-%d")
        posts = sorted(Path("_posts").glob(f"{today}-*.md"))
        if not posts:
            print(f"{today} の投稿がありません（_posts/{today}-*.md）", file=sys.stderr)
            return 1

    ng = 0
    lead_paid = lead_total = all_paid = all_total = topic_sum = 0
    for post in posts:
        if not post.is_file():
            print(f"NG {post}: ファイルがありません")
            ng += 1
            continue
        flags = flags_of(post)
        lead = flags[:LEAD]
        lead_paid += sum(lead)
        lead_total += len(lead)
        all_paid += sum(flags)
        all_total += len(flags)
        topic_sum += len(lead_topics(post))
        if sum(lead) > MAX_PAYWALLED_IN_LEAD and not summary_only:
            nums = [str(i + 1) for i, f in enumerate(lead) if f]
            print(f"NG {post}: 先頭{LEAD}本のうち {len(nums)} 本が会員限定（{', '.join(nums)}本目）。"
                  f"1本まで。いちばん大きいニュースを1本残し、残りを{LEAD + 1}本目より後ろに回す")
            ng += 1

    def pct(a, b):
        return f"{a * 100 // b}%" if b else "-"

    print(f"先頭{LEAD}本の会員限定 {lead_paid}/{lead_total} 枠（{pct(lead_paid, lead_total)}）、"
          f"全体 {all_paid}/{all_total} 本（{pct(all_paid, all_total)}）、"
          f"先頭{LEAD}本のトピック 平均 {topic_sum / max(len(posts), 1):.2f} 種、{len(posts)} 投稿")
    return 1 if ng else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
