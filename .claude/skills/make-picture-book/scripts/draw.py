#!/usr/bin/env python3
"""make-picture-book: 揺らぎの軸をシードと温度で引き、企画カードを出す。

使い方:
  python3 draw.py --age 3                      # シードは自動で決めて表示する
  python3 draw.py --age 3 --seed 42            # 同じシードと年齢なら同じカード
  python3 draw.py --age 3 --seed 42 --temperature 0.5
  python3 draw.py --age 3 --seed 42 --set voice=外の語り手 --set ending=家に帰る
  python3 draw.py --age 3 --json
  python3 draw.py --seed 42 --pick 一点 --count 5   # 条件を通った候補 5 つから 1 つを選ぶ番号

なぜ引くのか: 何も決めずに書くと、毎回いちばん無難な型・声・結末に寄る。
名作どうしで自由に揺らいでいる軸（references/axes.md）は、作り手の癖ではなく
引いて決め、シードを企画シートに残す。不変条件（SKILL.md）は引かない。

温度: 構成の型は data/classics.csv の年齢帯ごとの件数を重みにする。重みを 1/T 乗して
引くので、0 はいちばん多い型、1 は名作の分布どおり、1 より大きいほど珍しい型が出やすい。
重みのない軸（全選択肢が 1）は温度の影響を受けない。
軸ごとに「シード:軸名」で乱数を分けるので、ある軸の選択肢を増減しても他の軸の結果は変わらない。

--pick: 軸の内側でも、条件を通った候補（生活の一点、主役の案、相方）からモデルが選ぶと、
毎回いちばん浮かびやすい候補に寄る（実測 2026-12-13: 同じテーマで 4 企画作ると、一点は
4 回とも同じ、主役の案はほぼ同じ 3 つ組だった）。候補を書き出して条件で絞ったあと、
企画カードと同じシードでここから番号を引く。
"""
import argparse
import json
import random
import secrets
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import (STRUCTURE_TYPES, band_for_age, display_title, filter_catalog,
                     load_axes, load_catalog)

MAX_EXEMPLARS = 3


def allowed(option, band_id):
    return "ages" not in option or band_id in option["ages"]


def axis_options(axis, band, catalog):
    """年齢帯で選べる選択肢を [{id, note, weight}] で返す（純関数）。"""
    if axis.get("from_catalog"):
        rows = filter_catalog(catalog, catalog_ages=band["catalog"])
        counts = {t: 0 for t in STRUCTURE_TYPES}
        for row in rows:
            counts[row["structure_type"]] = counts.get(row["structure_type"], 0) + 1
        options = [{"id": t, "note": f"名作 {n} 冊", "weight": n} for t, n in counts.items() if n > 0]
        options += [dict(o, weight=o.get("weight", 1)) for o in axis.get("extra_options", [])
                    if allowed(o, band["id"])]
        return options
    only = axis.get("only_for", {}).get(band["id"])
    return [dict(o, weight=o.get("weight", 1)) for o in axis["options"]
            if allowed(o, band["id"]) and (only is None or o["id"] in only)]


def choose(options, temperature, rng):
    """重みを 1/T 乗して 1 つ選ぶ。T=0 は最大の重み（同点はシードで決める）。"""
    if temperature <= 0:
        top = max(o["weight"] for o in options)
        return rng.choice([o for o in options if o["weight"] == top])
    weights = [o["weight"] ** (1 / temperature) for o in options]
    return rng.choices(options, weights=weights, k=1)[0]


def pick_exemplars(catalog, band, structure, rng):
    """同じ年齢帯・同じ型の名作を、地域がばらけるように最大 3 冊選ぶ。"""
    rows = filter_catalog(catalog, catalog_ages=band["catalog"], structure=structure)
    if not rows:
        rows = [r for r in filter_catalog(catalog, catalog_ages=band["catalog"])
                if structure in r["other_techniques"]]
    rows = sorted(rows, key=lambda r: (r["region"], r["title_original"]))
    rng.shuffle(rows)
    picked, regions = [], set()
    for row in rows:
        if row["region"] not in regions:
            picked.append(row)
            regions.add(row["region"])
    for row in rows:
        if len(picked) >= MAX_EXEMPLARS:
            break
        if row not in picked:
            picked.append(row)
    return picked[:MAX_EXEMPLARS]


def draw(axes_data, catalog, age, seed, temperature=1.0, fixed=None):
    """企画カードを dict で返す（純関数）。fixed は {軸id または軸の日本語名: 選択肢id}。"""
    band = band_for_age(age, axes_data["bands"])
    known = {a["id"] for a in axes_data["axes"]}
    alias = {a["label"]: a["id"] for a in axes_data["axes"]}
    fixed = {alias.get(k, k): v for k, v in (fixed or {}).items()}
    unknown = set(fixed) - known
    if unknown:
        names = ", ".join(f"{a['id']}（{a['label']}）" for a in axes_data["axes"])
        raise ValueError(f"知らない軸: {', '.join(sorted(unknown))}（軸: {names}）")
    picks = []
    for axis in axes_data["axes"]:
        options = axis_options(axis, band, catalog)
        rng = random.Random(f"{seed}:{axis['id']}")
        if axis["id"] in fixed:
            match = [o for o in options if o["id"] == fixed[axis["id"]]]
            if not match:
                names = ", ".join(o["id"] for o in options)
                raise ValueError(f"{axis['id']}={fixed[axis['id']]} は {band['label']} では選べない（選べるもの: {names}）")
            option, how = match[0], "指定"
        else:
            option, how = choose(options, temperature, rng), "引いた"
        picks.append({"axis": axis["id"], "label": axis["label"], "choice": option["id"],
                      "note": option.get("note", ""), "how": how,
                      "alternatives": [o["id"] for o in options if o["id"] != option["id"]]})
    structure = next(p["choice"] for p in picks if p["axis"] == "structure")
    exemplars = pick_exemplars(catalog, band, structure, random.Random(f"{seed}:exemplars"))
    return {
        "seed": seed, "temperature": temperature, "age": age, "band": band["label"],
        "picks": picks,
        "exemplars": [{"title": display_title(r), "author": r["author"], "year": r["year_first"],
                       "region": r["region"], "techniques": r["techniques"],
                       "ja_edition": r["ja_edition"]} for r in exemplars],
    }


def pick(seed, name, count):
    """条件を通った count 個の候補から選ぶ番号（1 始まり）を返す（純関数）。"""
    if count < 1:
        raise ValueError("--count は 1 以上")
    return random.Random(f"{seed}:pick:{name}").randint(1, count)


def fmt_num(x):
    return f"{x:g}"


def format_card(card):
    age = fmt_num(card["age"])
    out = [f"## 企画カード（seed {card['seed']} / 温度 {fmt_num(card['temperature'])} / {age}歳 = {card['band']}）",
           "", "| 軸 | 選んだもの | 決め方 | 内容 |", "|---|---|---|---|"]
    for p in card["picks"]:
        out.append(f"| {p['label']} | {p['choice']} | {p['how']} | {p['note']} |")
    out += ["", "### 手本（働きを学ぶ。設定・名前・台詞は借りない）", ""]
    if card["exemplars"]:
        for e in card["exemplars"]:
            out.append(f"- {e['title']}（{e['author']}, {e['year']}, {e['region']}）: {e['techniques']}")
    else:
        out.append("- カタログに同じ年齢帯・同じ型の本がない。find_classics.py で近い型を探す")
    out += ["", f"再現するには: draw.py --age {age} --seed {card['seed']} --temperature {fmt_num(card['temperature'])}"
            + "".join(f" --set {p['axis']}={p['choice']}" for p in card["picks"] if p["how"] == "指定"),
            f"候補から選ぶとき（一点・主役・相方）: draw.py --seed {card['seed']} --pick <一点|主役|相方> --count <条件を通った候補の数>"]
    return "\n".join(out)


def parse_args(argv):
    parser = argparse.ArgumentParser(description="揺らぎの軸をシードと温度で引く")
    parser.add_argument("--age", type=float, help="対象年齢（歳、小数可）。--pick 以外では必須")
    parser.add_argument("--seed", type=int, help="省略すると自動で決めて表示する")
    parser.add_argument("--temperature", type=float, default=1.0)
    parser.add_argument("--set", action="append", default=[], metavar="軸=選択肢")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--pick", metavar="何を", help="候補から選ぶ番号を引く（一点・主役・相方）。--seed と --count が要る")
    parser.add_argument("--count", type=int, help="--pick で、条件を通った候補の数")
    return parser.parse_args(argv)


def main(argv):
    args = parse_args(argv)
    if args.pick:
        if args.seed is None or args.count is None:
            print("--pick には企画カードと同じ --seed と、候補の数 --count を渡す", file=sys.stderr)
            return 2
        try:
            n = pick(args.seed, args.pick, args.count)
        except ValueError as e:
            print(e, file=sys.stderr)
            return 2
        print(f"{args.pick}: 候補 {args.count} 個のうち {n} 番目を選ぶ（seed {args.seed}）")
        return 0
    if args.age is None:
        print("--age は必須（--pick のときを除く）", file=sys.stderr)
        return 2
    if not 0 <= args.temperature <= 5:
        print("温度は 0〜5 で指定する", file=sys.stderr)
        return 2
    fixed = {}
    for item in args.set:
        if "=" not in item:
            print(f"--set は 軸=選択肢 の形で書く: {item}", file=sys.stderr)
            return 2
        key, value = item.split("=", 1)
        fixed[key.strip()] = value.strip()
    seed = args.seed if args.seed is not None else secrets.randbelow(1_000_000)
    try:
        card = draw(load_axes(), load_catalog(), args.age, seed, args.temperature, fixed)
    except ValueError as e:
        print(e, file=sys.stderr)
        return 2
    print(json.dumps(card, ensure_ascii=False, indent=2) if args.json else format_card(card))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
