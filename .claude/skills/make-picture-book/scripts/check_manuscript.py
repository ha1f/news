#!/usr/bin/env python3
"""make-picture-book: 原稿の本文を数え、手順 6 の判定材料を出す。

使い方:
  python3 check_manuscript.py <原稿.md>          # Markdown の表で出力
  python3 check_manuscript.py <原稿.md> --json   # JSON で出力

原稿の書き方は references/manuscript-template.md に従う。数えるのは
「### 見開き」で始まる節の中の、`> ` で始まる行（本文の 1 行 = 印刷される 1 行）だけ。
行の中の空白は分かち書きの区切りとして扱う。漢字には `漢字《かんじ》` の形で
読みを付けると、読みでモーラを数える。読みのない漢字を含む行はモーラを数えない。

なぜ数えるのか: 文字量・モーラ・表記・繰り返しは、書いた本人が読み返しても
ずれに気づきにくい。数えられるものは数えて、判断（年齢に合うか、リズムが
崩れていないか）だけをエージェントが行う。閾値はこのスクリプトに持たせない
（年齢ごとの目安は references/age-profiles.md が唯一の置き場）。
"""
import json
import re
import sys
from dataclasses import dataclass, field

SPREAD_HEADING = re.compile(r"^###\s*(見開き.*)$")
SECTION_HEADING = re.compile(r"^#{1,3}\s")
BODY_LINE = re.compile(r"^\s*>\s?(.*)$")
RUBY = re.compile(r"[｜|]?([一-鿿々〆]+)《([ぁ-ゖァ-ヺー]+)》")

HIRAGANA = re.compile(r"[ぁ-ゖ]")
KATAKANA = re.compile(r"[ァ-ヺ]")
KANJI = re.compile(r"[一-鿿々〆]")
# 直前の仮名と合わせて 1 モーラになる小書きの仮名（っ・ッは 1 モーラなので含めない）
SMALL_KANA = set("ぁぃぅぇぉゃゅょゎァィゥェォャュョヮ")
# 長音として 1 モーラに数える記号。ダッシュ「——」は長音ではないので含めない
LONG_MARKS = set("ー〜～")
KANA_CLASS = "ぁ-ゖァ-ヺ"
MORA_UNIT = f"[{KANA_CLASS}][ぁぃぅぇぉゃゅょゎァィゥェォャュョヮ]?"
# オノマトペの候補。最終判断はエージェントが行うので、取りこぼしより拾いすぎを許す
ONOMATOPOEIA_PATTERNS = [
    ("反復", re.compile(f"((?:{MORA_UNIT}){{2}})\\1")),
    ("区切った反復", re.compile(f"(?<![{KANA_CLASS}])((?:{MORA_UNIT}){{1,3}}[ー〜～っッ]?)[ 　]+\\1(?![{KANA_CLASS}])")),
    ("AっBり", re.compile(f"[{KANA_CLASS}][っッ][{KANA_CLASS}][りリ]")),
    ("AんBり", re.compile(f"[{KANA_CLASS}][んン][{KANA_CLASS}][りリ]")),
    ("一発の音", re.compile(f"[{KANA_CLASS}]+(?:[ー〜～]+[んンっッ]?|[っッ])(?=$|[\\s、。！？!?…」』])")),
]
MIN_REFRAIN_CHARS = 4


@dataclass
class Spread:
    name: str
    lines: list = field(default_factory=list)


def parse_manuscript(text):
    """「### 見開き」の節ごとに本文の行（`> ` の行）を集める（純関数）。"""
    spreads = []
    current = None
    for raw in text.splitlines():
        heading = SPREAD_HEADING.match(raw.strip())
        if heading:
            current = Spread(heading.group(1).strip())
            spreads.append(current)
            continue
        if SECTION_HEADING.match(raw):
            current = None
            continue
        if current is None:
            continue
        body = BODY_LINE.match(raw)
        if body:
            line = body.group(1).rstrip()
            if line:
                current.lines.append(line)
    return spreads


def reading_of(line):
    """ルビ付きの漢字を読みに置き換えた文字列を返す。"""
    return RUBY.sub(lambda m: m.group(2), line)


def count_mora(text):
    """仮名と長音記号からモーラを数える。読みのない漢字を含めば None。"""
    if KANJI.search(text):
        return None
    mora = 0
    for ch in text:
        if ch in SMALL_KANA:
            continue
        if HIRAGANA.match(ch) or KATAKANA.match(ch) or ch in LONG_MARKS:
            mora += 1
    return mora


def char_count(line):
    """空白を除いた文字数（句読点を含む）。ルビの読みは数えない。"""
    shown = RUBY.sub(lambda m: m.group(1), line)
    return len(re.sub(r"\s", "", shown))


def normalize(line):
    return re.sub(r"[\s、。，．！？!?…「」『』・〜～ー—]", "", reading_of(line))


def onomatopoeia_in(line):
    found = []
    reading = reading_of(line)
    for label, pattern in ONOMATOPOEIA_PATTERNS:
        for m in pattern.finditer(reading):
            found.append({"form": label, "text": m.group(0)})
    return found


def analyze(spreads):
    """見開きごとの数と全体の集計を dict で返す（純関数）。"""
    per_spread = []
    totals = {"spreads": len(spreads), "empty_spreads": 0, "lines": 0, "chars": 0,
              "mora": 0, "mora_unknown_lines": 0, "hiragana": 0, "katakana": 0,
              "kanji": 0}
    kanji_seen = {}
    occurrences = {}
    onomatopoeia = []
    for spread in spreads:
        lines = []
        for line in spread.lines:
            chunks = [c for c in line.split() if c]
            chunk_mora = [count_mora(reading_of(c)) for c in chunks]
            mora = None if None in chunk_mora else sum(chunk_mora)
            shown = RUBY.sub(lambda m: m.group(1), line)
            lines.append({"text": line, "chars": char_count(line), "mora": mora,
                          "chunk_mora": chunk_mora})
            totals["lines"] += 1
            totals["chars"] += char_count(line)
            if mora is None:
                totals["mora_unknown_lines"] += 1
            else:
                totals["mora"] += mora
            totals["hiragana"] += len(HIRAGANA.findall(shown))
            totals["katakana"] += len(KATAKANA.findall(shown))
            for ch in KANJI.findall(shown):
                totals["kanji"] += 1
                kanji_seen.setdefault(ch, set()).add(spread.name)
            key = normalize(line)
            if len(key) >= MIN_REFRAIN_CHARS:
                occurrences.setdefault(key, []).append(spread.name)
            for hit in onomatopoeia_in(line):
                onomatopoeia.append({**hit, "spread": spread.name})
        if not spread.lines:
            totals["empty_spreads"] += 1
        per_spread.append({
            "name": spread.name,
            "lines": lines,
            "chars": sum(l["chars"] for l in lines),
            "max_line_mora": max((l["mora"] for l in lines if l["mora"] is not None),
                                 default=0),
        })
    letters = totals["hiragana"] + totals["katakana"] + totals["kanji"]
    totals["hiragana_ratio"] = round(totals["hiragana"] / letters, 3) if letters else 0
    totals["katakana_ratio"] = round(totals["katakana"] / letters, 3) if letters else 0
    refrains = [{"line": key, "spreads": names} for key, names in occurrences.items()
                if len(set(names)) >= 2]
    return {
        "totals": totals,
        "spreads": per_spread,
        "refrains": refrains,
        "onomatopoeia": onomatopoeia,
        "kanji": sorted(kanji_seen),
    }


def format_report(result):
    t = result["totals"]
    out = ["## 全体", "",
           "| 項目 | 値 |", "|---|---|",
           f"| 見開き | {t['spreads']}（本文なし {t['empty_spreads']}） |",
           f"| 本文の行 | {t['lines']} |",
           f"| 文字数（空白を除く） | {t['chars']} |",
           f"| モーラ | {t['mora']}（数えられない行 {t['mora_unknown_lines']}） |",
           f"| ひらがな率 / カタカナ率 | {t['hiragana_ratio']} / {t['katakana_ratio']} |",
           f"| 漢字 | {t['kanji']}字 {''.join(result['kanji']) or 'なし'} |",
           "", "## 見開きごと", "",
           "| 見開き | 文字数 | 最長行のモーラ | 行ごとのモーラ（区切りごと） |",
           "|---|---|---|---|"]
    for s in result["spreads"]:
        detail = " / ".join(
            "?" if l["mora"] is None else
            f"{l['mora']}（{'+'.join('?' if m is None else str(m) for m in l['chunk_mora'])}）"
            for l in s["lines"]) or "本文なし"
        out.append(f"| {s['name']} | {s['chars']} | {s['max_line_mora']} | {detail} |")
    out += ["", "## 2 つ以上の見開きに出る行（繰り返し）", ""]
    out += [f"- {r['line']}: {', '.join(r['spreads'])}" for r in result["refrains"]] or ["- なし"]
    out += ["", "## オノマトペの候補（判定はエージェントが行う）", ""]
    out += [f"- {o['spread']}: {o['text']}（{o['form']}）" for o in result["onomatopoeia"]] or ["- なし"]
    return "\n".join(out)


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    with open(args[0], encoding="utf-8") as f:
        spreads = parse_manuscript(f.read())
    if not spreads:
        print("「### 見開き」で始まる節が見つからない。references/manuscript-template.md の形で書く",
              file=sys.stderr)
        return 1
    result = analyze(spreads)
    if "--json" in argv:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(format_report(result))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
