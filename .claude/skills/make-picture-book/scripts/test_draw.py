#!/usr/bin/env python3
"""draw.py・catalog.py と data/ のユニットテスト。実行: python3 test_draw.py"""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import (STRUCTURE_TYPES, TECHNIQUE_TAGS, band_for_age, filter_catalog,
                     load_axes, load_catalog)
from draw import axis_options, choose, draw
from draw import pick as pick_number

AXES = load_axes()
CATALOG = load_catalog()


def pick(card, axis):
    return next(p["choice"] for p in card["picks"] if p["axis"] == axis)


class DataTest(unittest.TestCase):
    """data/ の中身が語彙と年齢帯の定義に合っているか（手で足したときの typo を止める）。"""

    def test_catalog_vocabulary(self):
        self.assertEqual(len(CATALOG), 179)
        bands = {c for b in AXES["bands"] for c in b["catalog"]}
        for row in CATALOG:
            self.assertIn(row["structure_type"], STRUCTURE_TYPES, row["title_original"])
            self.assertIn(row["age_band"], bands, row["title_original"])
            self.assertIn(row["region"], ("日本", "英語圏", "非英語圏"))
            for tag in row["tags"]:
                self.assertIn(tag, TECHNIQUE_TAGS, row["title_original"])

    def test_axis_ages_are_known_bands(self):
        band_ids = {b["id"] for b in AXES["bands"]}
        for axis in AXES["axes"]:
            for option in axis.get("options", []) + axis.get("extra_options", []):
                self.assertTrue(set(option.get("ages", [])) <= band_ids, option["id"])
            for band_id in axis.get("only_for", {}):
                self.assertIn(band_id, band_ids)

    def test_every_band_has_options_on_every_axis(self):
        for band in AXES["bands"]:
            for axis in AXES["axes"]:
                self.assertTrue(axis_options(axis, band, CATALOG), (band["id"], axis["id"]))


class BandTest(unittest.TestCase):
    def test_switch_points(self):
        self.assertEqual(band_for_age(2.4, AXES["bands"])["id"], "baby")
        self.assertEqual(band_for_age(2.5, AXES["bands"])["id"], "toddler")
        self.assertEqual(band_for_age(5, AXES["bands"])["id"], "preschool")
        self.assertEqual(band_for_age(7, AXES["bands"])["id"], "school")


class DrawTest(unittest.TestCase):
    def test_same_seed_same_card(self):
        self.assertEqual(draw(AXES, CATALOG, 3, 42), draw(AXES, CATALOG, 3, 42))

    def test_different_seeds_vary(self):
        cards = {tuple(p["choice"] for p in draw(AXES, CATALOG, 3, s)["picks"]) for s in range(20)}
        self.assertGreater(len(cards), 10)

    def test_baby_constraints(self):
        for seed in range(50):
            card = draw(AXES, CATALOG, 1, seed)
            self.assertEqual(pick(card, "drive"), "形式")
            self.assertNotIn(pick(card, "structure"), ("行って帰る", "逆転・オチ"))
            self.assertNotIn(pick(card, "laugh"), ("だまし・勘違いの筋", "タブー", "言葉遊び"))

    def test_trick_plots_wait_until_five(self):
        for seed in range(50):
            self.assertNotEqual(pick(draw(AXES, CATALOG, 4, seed), "laugh"), "だまし・勘違いの筋")

    def test_zero_temperature_takes_most_common_structure(self):
        band = band_for_age(3, AXES["bands"])
        rows = filter_catalog(CATALOG, catalog_ages=band["catalog"])
        counts = {}
        for r in rows:
            counts[r["structure_type"]] = counts.get(r["structure_type"], 0) + 1
        top = max(counts, key=counts.get)
        for seed in range(5):
            self.assertEqual(pick(draw(AXES, CATALOG, 3, seed, temperature=0), "structure"), top)

    def test_high_temperature_flattens(self):
        options = [{"id": "a", "weight": 30}, {"id": "b", "weight": 1}]
        rng = random.Random(0)
        cold = sum(choose(options, 0.3, rng)["id"] == "b" for _ in range(2000))
        hot = sum(choose(options, 3.0, rng)["id"] == "b" for _ in range(2000))
        self.assertLess(cold, hot)

    def test_fixed_axis_is_kept_and_others_unchanged(self):
        free = draw(AXES, CATALOG, 3, 42)
        fixed = draw(AXES, CATALOG, 3, 42, fixed={"voice": "主人公の一人称"})
        self.assertEqual(pick(fixed, "voice"), "主人公の一人称")
        for axis in ("drive", "structure", "ending", "name"):
            self.assertEqual(pick(fixed, axis), pick(free, axis))

    def test_fixed_accepts_japanese_label(self):
        by_id = draw(AXES, CATALOG, 4, 5, fixed={"distance": "群れ"})
        by_label = draw(AXES, CATALOG, 4, 5, fixed={"主役と読者の距離": "群れ"})
        self.assertEqual(by_id, by_label)

    def test_fixed_option_must_fit_age(self):
        with self.assertRaises(ValueError):
            draw(AXES, CATALOG, 3, 42, fixed={"voice": "語り手なし"})
        with self.assertRaises(ValueError):
            draw(AXES, CATALOG, 3, 42, fixed={"nope": "x"})

    def test_exemplars_match_band_and_structure(self):
        for seed in range(30):
            card = draw(AXES, CATALOG, 3, seed)
            structure = pick(card, "structure")
            if structure not in STRUCTURE_TYPES:
                continue
            titles = {e["title"] for e in card["exemplars"]}
            self.assertTrue(titles)
            self.assertLessEqual(len(titles), 3)


class FilterTest(unittest.TestCase):
    def test_tags_are_all_required(self):
        rows = filter_catalog(CATALOG, tags=["累積", "リフレイン"])
        self.assertTrue(rows)
        for r in rows:
            self.assertIn("累積", r["tags"])
            self.assertIn("リフレイン", r["tags"])

    def test_extra_structure_reads_other_techniques(self):
        rows = filter_catalog(CATALOG, structure="変身")
        self.assertTrue(rows)
        self.assertTrue(all("変身" in r["other_techniques"] for r in rows))

    def test_pick_is_deterministic_and_in_range(self):
        for count in (1, 3, 6):
            n = pick_number(7, "一点", count)
            self.assertEqual(n, pick_number(7, "一点", count))
            self.assertTrue(1 <= n <= count)

    def test_pick_varies_by_seed_and_name(self):
        self.assertGreater(len({pick_number(s, "主役", 3) for s in range(30)}), 1)
        self.assertNotEqual([pick_number(s, "一点", 5) for s in range(20)], [pick_number(s, "主役", 5) for s in range(20)])

    def test_pick_rejects_zero(self):
        with self.assertRaises(ValueError):
            pick_number(1, "一点", 0)

    def test_query_matches_title(self):
        self.assertTrue(filter_catalog(CATALOG, query="ぐりとぐら"))


if __name__ == "__main__":
    unittest.main()
