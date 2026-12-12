"""make-picture-book: 名作カタログ（data/classics.csv）と揺らぎの軸（data/axes.json）の読み込み。

draw.py と find_classics.py が共有する。カタログの型・技法タグは要約と知識から
付けたもので、ページごとには確かめていない（references/sources.md）。
"""
import csv
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CATALOG_PATH = DATA_DIR / "classics.csv"
AXES_PATH = DATA_DIR / "axes.json"

STRUCTURE_TYPES = ["反復と崩し", "累積", "問いと答え", "行って帰る", "列挙・ずかん",
                   "一日・時間の流れ", "探す・数える", "呼びかけ・対話", "逆転・オチ", "静かな詩"]
TECHNIQUE_TAGS = ["リフレイン", "累積", "三段反復", "めくりで明かす", "問いと答え", "文と絵のずれ",
                  "読者だけが知っている", "呼びかけ・参加", "韻と定型", "オノマトペ中心", "行って帰る",
                  "円環の結末", "列挙・ずかん", "ギャップのあるキャラ", "いたずらな主人公", "安全な怖さ",
                  "食べ物", "しかけ", "文字なし", "寝る前", "ナンセンス", "シリーズキャラ"]


def load_catalog(path=CATALOG_PATH):
    rows = []
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row["tags"] = [t.strip() for t in row["techniques"].split(";") if t.strip()]
            rows.append(row)
    return rows


def load_axes(path=AXES_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def band_for_age(age, bands):
    """年齢（歳、小数可）から年齢帯を返す（純関数）。"""
    for band in bands:
        if band["min_age"] <= age < band["max_age"]:
            return band
    raise ValueError(f"年齢 {age} に合う年齢帯がない")


def structure_matches(row, structure):
    """10型は structure_type で、axes.json で足した型（変身など）は other_techniques の記述で引く。"""
    if structure in STRUCTURE_TYPES:
        return row["structure_type"] == structure
    return structure in row["other_techniques"]


def extra_structures(axes_data):
    axis = next(a for a in axes_data["axes"] if a["id"] == "structure")
    return [o["id"] for o in axis.get("extra_options", [])]


def filter_catalog(rows, catalog_ages=None, structure=None, tags=(), region=None, query=None):
    """条件に合う行を返す（純関数）。tags は全部を含む行だけ残す。"""
    out = []
    for row in rows:
        if catalog_ages and row["age_band"] not in catalog_ages:
            continue
        if structure and not structure_matches(row, structure):
            continue
        if any(t not in row["tags"] for t in tags):
            continue
        if region and row["region"] != region:
            continue
        if query and not any(query in row[k] for k in ("title_original", "title_ja", "author", "illustrator")):
            continue
        out.append(row)
    return out


def display_title(row):
    ja, original = row["title_ja"].strip(), row["title_original"].strip()
    if not ja or ja in ("なし", "未確認", "なし/未確認"):
        return original
    return ja if ja == original else f"{ja}（{original}）"
