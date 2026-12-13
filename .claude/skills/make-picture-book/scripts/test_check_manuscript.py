#!/usr/bin/env python3
"""check_manuscript.py の純関数のユニットテスト。実行: python3 test_check_manuscript.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_manuscript import (analyze, char_count, count_mora, onomatopoeia_in,
                              parse_manuscript, reading_of)

MANUSCRIPT = """# かさぶたくん（架空の例）

## 企画シート

> これは企画シートの引用なので数えない

## 台割

### 見開き 1（p2-3）

- めくりの役割: 問い
- 本文:
  > かさぶたくんは まいにち ころころ
  > はがれたくない

### 見開き 2（p4-5）

- 本文:
  > ふんわり ふとんで どてっ。
  > はがれたくない

### 見開き 3（p6-7）

- 本文: なし（絵だけ）

## 絵の指示

> ここも数えない
"""


class MoraTest(unittest.TestCase):
    def test_small_kana_joins_previous(self):
        self.assertEqual(count_mora("きゃべつ"), 3)

    def test_sokuon_hatsuon_and_long_vowel_count(self):
        self.assertEqual(count_mora("どてっ"), 3)
        self.assertEqual(count_mora("びよーん"), 4)
        self.assertEqual(count_mora("おいし〜い"), 5)

    def test_katakana_and_punctuation(self):
        self.assertEqual(count_mora("パンやさん！"), 5)

    def test_kanji_without_reading_is_unknown(self):
        self.assertIsNone(count_mora("山へ"))

    def test_ruby_reading_is_counted(self):
        self.assertEqual(reading_of("山《やま》へ"), "やまへ")
        self.assertEqual(count_mora(reading_of("｜山《やま》へ")), 3)

    def test_char_count_ignores_spaces_and_ruby_reading(self):
        self.assertEqual(char_count("山《やま》へ いく。"), 5)


class ParseTest(unittest.TestCase):
    def test_only_body_lines_in_spreads(self):
        spreads = parse_manuscript(MANUSCRIPT)
        self.assertEqual([s.name for s in spreads],
                         ["見開き 1（p2-3）", "見開き 2（p4-5）", "見開き 3（p6-7）"])
        self.assertEqual(spreads[0].lines, ["かさぶたくんは まいにち ころころ", "はがれたくない"])
        self.assertEqual(spreads[2].lines, [])


class AnalyzeTest(unittest.TestCase):
    def setUp(self):
        self.result = analyze(parse_manuscript(MANUSCRIPT))

    def test_totals(self):
        t = self.result["totals"]
        self.assertEqual(t["spreads"], 3)
        self.assertEqual(t["empty_spreads"], 1)
        self.assertEqual(t["lines"], 4)
        self.assertEqual(t["kanji"], 0)
        self.assertEqual(t["mora_unknown_lines"], 0)

    def test_chunk_mora(self):
        first = self.result["spreads"][0]["lines"][0]
        self.assertEqual(first["chunk_mora"], [7, 4, 4])
        self.assertEqual(first["mora"], 15)

    def test_refrain_across_spreads(self):
        lines = [r["line"] for r in self.result["refrains"]]
        self.assertIn("はがれたくない", lines)

    def test_onomatopoeia_forms(self):
        forms = {(o["text"], o["form"]) for o in self.result["onomatopoeia"]}
        self.assertIn(("ころころ", "反復"), forms)
        self.assertIn(("ふんわり", "AんBり"), forms)
        self.assertIn(("どてっ", "一発の音"), forms)

    def test_spaced_repetition(self):
        texts = [o["text"] for o in onomatopoeia_in("ぐう ぐう ぐう")]
        self.assertIn("ぐう ぐう", texts)
        self.assertEqual(onomatopoeia_in("いぬ と ねこ"), [])

    def test_reduplication_with_small_kana(self):
        texts = [o["text"] for o in onomatopoeia_in("きゃっきゃっ わらう")]
        self.assertIn("きゃっきゃっ", texts)


if __name__ == "__main__":
    unittest.main()
