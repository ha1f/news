#!/usr/bin/env python3
"""curate-news の出力（output/ 配下の .md）から、有料読者向けメール本文（HTML/テキスト）を作る (#528)。

決定的: 同じ入力から常に同じ出力。記事本文・画像は扱わず、リンクと既存の要約（リード・読みどころ）と、--footer で渡したフッタだけを使う。
入力・出力とも gitignore 対象の `.claude/skills/curate-news/output/` に置き、公開 repo にコミットしない。
入力・出力先とも、resolve した実体が `.claude/skills/curate-news/output/` の下にないと拒否する（`_posts/` や公開物の下に書かない）。

使い方: python3 .claude/scripts/render_email_body.py <output/{日付}-{ハッシュ}.md> [--out-dir DIR] [--footer FOOTER.json] [--name フィード名]
出力: <out-dir>/{入力の stem}.html と .txt（既定の out-dir は入力と同じディレクトリ）

件名（HTML の <title>。send_email.py が --subject の無いときに使う）と、テキスト版・HTML 版の先頭の見出しは同じ文にする (#703):
  {フィード名}｜{1本目の見出し}ほかN本（M/D）
curate-news の出力の見出し「ニュース (日時 JST)」は全フィード・毎日同じで、受信箱で区別できないので件名に使わない。
フィード名は --name（paid_daily.py がプロファイルの front matter の title から渡す）。無ければ「{フィード名}｜」を省く。

curate-news の出力の末尾の `セレンディピティ枠: {番号, ...}` 行（興味の外からあえて選んだ記事の番号）を読み、
その番号の記事にだけ、サイトの日次ページ（_layouts/post.html, #619）と同じ「興味の外から、視野を広げる1本」の印を
読みどころの前に付ける (#704)。行が無い・番号が範囲外・数字でないときは印を付けないだけで、止めない。

HTML 版では、ラベルの媒体とリンク先が違う項目（HN・はてブ経由など）にだけ、見出しリンクの直後に遷移先のドメインを出す (#722)。
判定はサイトの日次ページ（_layouts/post.html, #183）と同じで、check_link_domains.py の label_matches を共有し、
ラベルの媒体のドメインは _data/source_domains.json から引く。一致する項目には出さない（#294 の二重表示を作らない）。
テキスト版は各項目の下に URL を丸ごと載せているので足さない。表を読めないときは警告して、遷移先を出さずに本文は作る。

--footer を渡すと、本文の末尾に送信者の名称と配信停止の案内を入れる（特定電子メール法 4 条の表示。#595）。
文面は公開 repo に置かず、有料 run の ROOT_DIR（private repo）の footer.json から渡す:
  {"sender": "送信者の氏名又は名称", "unsubscribe_url": "{{ unsubscribe_url }}", "lines": ["住所: ...", "問い合わせ: ..."]}
unsubscribe_url は https の URL か、配信サービスが購読者ごとに差し込む配信停止リンクの変数（`{{ unsubscribe_url }}`）。lines は任意。
"""
import argparse
import functools
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

ITEM_RE = re.compile(
    r"^\d+\.\s+\[(?P<title>.+?)\]\((?P<url>https?://\S+)\)(?:\s+\((?P<source>[^)]*)\))?\s*(?:<br>\s*(?P<note>.*))?$"
)
NUMBERED_RE = re.compile(r"^\d+\.\s")
ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / ".claude" / "skills" / "curate-news" / "output"
HEADING_RE = re.compile(r"^##\s+(?P<heading>.+?)\s*$")
# 配信停止の案内先: https の URL か、配信サービスが購読者ごとに差し込む配信停止リンクの変数（Buttondown の
# {{ unsubscribe_url }}）。別の変数（{{ subscriber.email }} 等）の書き間違いを通さないよう、変数名はこれだけにする。
# 配信サービスを変えたら send_email.py の PROVIDER と一緒にここを差し替える
UNSUBSCRIBE_RE = re.compile(r"^(?:https://\S+|\{\{\s*unsubscribe_url\s*\}\})$")
# フッタを入れた HTML の印。send_email.py --send はこれの無い本文を送らない（記事由来の文字列はエスケープされるので偽造されない）
FOOTER_MARK = "<!-- footer: sender, unsubscribe -->"
# curate-news の出力の末尾の「セレンディピティ枠: 3, 7」行（SKILL.md ステップ5）
# 書き方の揺れ（全角数字・全角カンマ・「[2, 3]」・「2（宇宙）」・箇条書きや太字）で印が黙って落ちないよう、
# NFKC で揃えてから数字を全部拾う
SERENDIPITY_RE = re.compile(r"^[-*\s]*セレンディピティ枠[*\s]*:\s*(?P<nums>.*)$")
# 印の文言はサイトの日次ページ（_layouts/post.html）と揃える
SERENDIPITY_LABEL = "興味の外から、視野を広げる1本"
# curate-news の出力の見出し「ニュース (2026-11-25 07:00 JST)」から日付を取る
HEADING_DATE_RE = re.compile(r"(?P<y>\d{4})-(?P<m>\d{2})-(?P<d>\d{2})")
# 件名に入れる1本目の見出しの上限（受信箱の一覧で切れる前に、フィード名と本数・日付まで見えるように）
TOP_TITLE_MAX = 40
# ラベルの媒体 → 記事ドメインの表（gen_source_domains.py がソース定義から生成し、サイトの Liquid と共有）
SOURCE_DOMAINS = ROOT / "_data" / "source_domains.json"
NAME_MAX = 30


def check_name(name):
    """フィード名（件名の先頭）。1行・空でない・長すぎない。不正なら ValueError。"""
    if not isinstance(name, str) or not name.strip() or "\n" in name or "\r" in name:
        raise ValueError("フィード名が空か、改行を含む")
    name = name.strip()
    if len(name) > NAME_MAX:
        raise ValueError(f"フィード名が {NAME_MAX} 字を超える")
    return name


def make_subject(doc, name=None):
    """件名と先頭の見出しに使う文。フィード名・その日の1本目の見出し・本数・日付から作る。"""
    items = doc["items"]
    top = items[0]["title"].strip() if items else ""
    if len(top) > TOP_TITLE_MAX:
        top = top[:TOP_TITLE_MAX - 1].rstrip() + "…"
    rest = f"ほか{len(items) - 1}本" if len(items) > 1 else ""
    m = HEADING_DATE_RE.search(doc.get("heading") or "")
    day = f"（{int(m['m'])}/{int(m['d'])}）" if m else ""
    prefix = f"{name}｜" if name else ""
    return f"{prefix}{top}{rest}{day}"


def load_footer(path):
    """footer.json を読み、{sender, unsubscribe_url, lines} を返す。未設定・空・不正なら ValueError。"""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except OSError:
        raise ValueError(f"{Path(path).name} が無いか読めない")
    except ValueError as e:
        raise ValueError(f"{Path(path).name} が JSON でない: {e}")
    if not isinstance(data, dict):
        raise ValueError("フッタは {\"sender\": ..., \"unsubscribe_url\": ...} の形にする")

    def one_line(v):
        return isinstance(v, str) and v.strip() and "\n" not in v and "\r" not in v

    sender = data.get("sender")
    if not one_line(sender):
        raise ValueError("sender（送信者の氏名又は名称）が無いか空")
    url = data.get("unsubscribe_url")
    if not isinstance(url, str) or not UNSUBSCRIBE_RE.match(url.strip()):
        raise ValueError("unsubscribe_url（配信停止の案内先）が無いか、https の URL・テンプレート変数のどちらでもない")
    lines = data.get("lines", [])
    if not isinstance(lines, list) or not all(one_line(x) for x in lines):
        raise ValueError("lines は空でない1行の文字列の配列にする")
    return {"sender": sender.strip(), "unsubscribe_url": url.strip(), "lines": [x.strip() for x in lines]}


def footer_text_lines(footer):
    return [
        f"このメールは {footer['sender']} がお送りしています。",
        f"配信を停止する（今後受け取らない）場合: {footer['unsubscribe_url']}",
        *footer["lines"],
    ]


def parse(text):
    """output の markdown を {heading, lead, items[{title,url,source,note,serendipity}]} に分解する。"""
    heading = ""
    lead = []
    items = []
    picked = set()
    for raw in text.splitlines():
        line = raw.rstrip()
        s = SERENDIPITY_RE.match(unicodedata.normalize("NFKC", line).strip())
        if s:
            nums = {int(t) for t in re.findall(r"\d+", s["nums"])}
            if not nums:
                print(f"警告: セレンディピティ枠の行から番号を読めない（印を付けない）: {line.strip()}", file=sys.stderr)
            picked |= nums
            continue
        m = ITEM_RE.match(line)
        if m:
            items.append({"title": m["title"], "url": m["url"], "source": m["source"] or "", "note": (m["note"] or "").strip()})
            continue
        if items and line.startswith((" ", "\t")) and line.strip():
            note = line.strip()
            items[-1]["note"] = (items[-1]["note"] + " " + note).strip()
            continue
        h = HEADING_RE.match(line)
        if h and not heading:
            heading = h["heading"]
            continue
        if not items and line.strip() and not line.startswith("---"):
            lead.append(line.strip())
    for i, it in enumerate(items, 1):
        it["serendipity"] = i in picked
    stray = sorted(n for n in picked if not 1 <= n <= len(items))
    if stray:
        print(f"警告: セレンディピティ枠の番号 {stray} が記事 {len(items)} 本の範囲外（印を付けない）", file=sys.stderr)
    return {"heading": heading, "lead": " ".join(lead), "items": items}


@functools.lru_cache(maxsize=None)
def _domain_judge():
    """(host_of, label_matches, 表) か、読めなければ None（警告は1回だけ）。"""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import check_link_domains

        table = json.loads(SOURCE_DOMAINS.read_text(encoding="utf-8"))
        if not isinstance(table, dict):
            raise ValueError(f"{SOURCE_DOMAINS} が表（object）でない")
        return check_link_domains.host_of, check_link_domains.label_matches, table
    except (OSError, ValueError, ImportError) as ex:
        print(f"警告: 遷移先ドメインの判定表を読めない（遷移先を出さない）: {ex}", file=sys.stderr)
        return None


def link_domain(url, source):
    """ラベルの媒体とリンク先が違う項目なら遷移先のホスト（www. を除く）、一致するか判定できなければ ""。"""
    judge = _domain_judge()
    if judge is None:
        return ""
    host_of, label_matches, table = judge
    host = host_of(url)
    name = source.split("・")[0].strip()
    return "" if not host or label_matches(host, name, table) else host


def render_text(doc, footer=None, name=None):
    out = [make_subject(doc, name), ""]
    if doc["lead"]:
        out += [doc["lead"], ""]
    for i, it in enumerate(doc["items"], 1):
        src = f" ({it['source']})" if it["source"] else ""
        out.append(f"{i}. {it['title']}{src}")
        if it.get("serendipity"):
            out.append(f"   ［{SERENDIPITY_LABEL}］")
        if it["note"]:
            out.append(f"   {it['note']}")
        out += [f"   {it['url']}", ""]
    if footer:
        out += ["--", *footer_text_lines(footer)]
    return "\n".join(out).rstrip() + "\n"


def render_html(doc, footer=None, name=None):
    e = html.escape
    subject = make_subject(doc, name)
    parts = [
        '<!DOCTYPE html>',
        '<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
        f"<title>{e(subject)}</title></head>",
        '<body style="margin:0;padding:16px;font-family:sans-serif;line-height:1.6;color:#222;">',
        '<div style="max-width:640px;margin:0 auto;">',
    ]
    parts.append(f'<h2 style="font-size:18px;margin:0 0 12px;">{e(subject)}</h2>')
    if doc["lead"]:
        parts.append(f'<p style="margin:0 0 16px;">{e(doc["lead"])}</p>')
    parts.append('<ol style="padding-left:20px;margin:0;">')
    for it in doc["items"]:
        src = f' <span style="color:#666;">({e(it["source"])})</span>' if it["source"] else ""
        host = link_domain(it["url"], it["source"])
        if host:
            src = f' <span style="font-size:13px;color:#666;">↗ {e(host)}</span>' + src
        note = f'<br><span>{e(it["note"])}</span>' if it["note"] else ""
        if it.get("serendipity"):
            note = (f'<br><span style="font-size:13px;color:#7a4b00;background:#fff4dc;padding:0 4px;border-radius:3px;">'
                    f'{e(SERENDIPITY_LABEL)}</span>') + note
        parts.append(
            f'<li style="margin:0 0 14px;"><a href="{e(it["url"], quote=True)}">{e(it["title"])}</a>{src}{note}</li>'
        )
    parts.append("</ol>")
    if footer:
        url = e(footer["unsubscribe_url"], quote=True)
        parts += [
            FOOTER_MARK,
            '<hr style="border:none;border-top:1px solid #ddd;margin:24px 0 12px;">',
            '<p style="margin:0;font-size:12px;color:#666;">',
            f"このメールは {e(footer['sender'])} がお送りしています。<br>",
            f'配信を停止する（今後受け取らない）場合: <a href="{url}">配信停止</a>',
            *(f"<br>{e(x)}" for x in footer["lines"]),
            "</p>",
        ]
    parts += ["</div>", "</body></html>"]
    return "\n".join(parts) + "\n"


def _under_output(p):
    return p.resolve().is_relative_to(OUTPUT_DIR.resolve())


def check_paths(src, out_dir):
    """入力ファイル・出力先とも、curate-news の output/ の下にあること。

    この output/ は gitignore 対象なので、公開 repo・Pages に出ない。名前が `output` なだけの別の
    ディレクトリ（`_posts/output`、repo ルートの `output` など）は gitignore されないので受け付けない。
    """
    if not _under_output(src):
        raise SystemExit(f"入力 {src} が {OUTPUT_DIR.relative_to(ROOT)}/ の下にない")
    if not _under_output(out_dir):
        raise SystemExit(f"出力先 {out_dir} が {OUTPUT_DIR.relative_to(ROOT)}/ の下にない。公開される場所に書かないため、ここだけ受け付ける")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("input", type=Path)
    ap.add_argument("--out-dir", type=Path)
    ap.add_argument("--footer", type=Path, help="送信者の名称と配信停止の案内（footer.json）")
    ap.add_argument("--name", help="フィード名（件名と先頭の見出しの頭に付ける）")
    args = ap.parse_args(argv)
    src = args.input
    out_dir = args.out_dir or src.parent
    check_paths(src, out_dir)
    footer = None
    if args.footer:
        try:
            footer = load_footer(args.footer)
        except ValueError as e:
            raise SystemExit(f"フッタを読めない: {e}")
    name = None
    if args.name is not None:
        try:
            name = check_name(args.name)
        except ValueError as e:
            raise SystemExit(f"--name を使えない: {e}")
    text = src.read_text(encoding="utf-8")
    doc = parse(text)
    numbered = sum(1 for ln in text.splitlines() if NUMBERED_RE.match(ln))
    if numbered != len(doc["items"]):
        raise SystemExit(f"番号付き行 {numbered} 件に対し記事を {len(doc['items'])} 件しか読めなかった（記事を取りこぼしている）")
    if not doc["items"]:
        raise SystemExit(f"{src} から記事を1件も読めなかった（形式が curate-news の出力と違う）")
    outs = {out_dir / f"{src.stem}.html": render_html(doc, footer, name),
            out_dir / f"{src.stem}.txt": render_text(doc, footer, name)}
    for dst in outs:
        # 出力ファイル自体が output/ の外への symlink でないこと、入力を上書きしないこと
        if not _under_output(dst) or dst.resolve() == src.resolve():
            raise SystemExit(f"書き込み先 {dst} が {OUTPUT_DIR.relative_to(ROOT)}/ の外を指すか、入力と同じ")
    out_dir.mkdir(parents=True, exist_ok=True)
    for dst, body in outs.items():
        dst.write_text(body, encoding="utf-8")
    print(f"{src.stem}: {len(doc['items'])} 件")
    return 0


if __name__ == "__main__":
    sys.exit(main())
