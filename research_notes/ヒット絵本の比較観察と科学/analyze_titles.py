#!/usr/bin/env python3
"""ヒット絵本とふつうの絵本の「タイトル・主人公名」の音と形を比べる。

使い方:
    python3 analyze_titles.py                # 同じフォルダの title_dataset.csv を読む
    python3 analyze_titles.py path/to.csv

標準ライブラリだけで動く（scipy 不要）。検定は自前実装:
  - Fisher の正確確率検定（両側、超幾何分布の確率が観測値以下の表を合計）
  - Mann-Whitney U（正規近似・同順位補正）と Cliff's delta
  - 割合の差のブートストラップ 95% CI（percentile、5000 回、seed 固定）
  - Cochran-Mantel-Haenszel（関数 cmh だけ残してある。古い時代の対照群を作れなかったので
    main() では使っていない。詳しくは sample_baseline.py の docstring）
  - Benjamini-Hochberg の FDR 補正（特徴量の族ごと）

入力 CSV の列のうち、音の特徴（モーラ数・半濁音など）は読み (title_yomi) から
このスクリプトが自動で計算する。手で付けた列（述語・疑問・食べ物など）は CSV にある。
"""
import csv, math, os, random, sys, statistics
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'title_dataset.csv')
SEED = 20261212
B = 5000

# ---------------------------------------------------------------- kana utils
SMALL = set('ゃゅょぁぃぅぇぉゎ')
P_SOUND = set('ぱぴぷぺぽ')
VOICED = set('がぎぐげござじずぜぞだぢづでどばびぶべぼゔ')


def to_hira(s):
    out = []
    for c in s:
        o = ord(c)
        if 0x30A1 <= o <= 0x30F6:
            out.append(chr(o - 0x60))
        else:
            out.append(c)
    return ''.join(out)


def morae(yomi):
    """読み（ひらがな・空白区切り可）をモーラの列にする。かな以外があれば None。"""
    s = to_hira(yomi).replace(' ', '').replace('・', '').replace('　', '')
    ms = []
    for c in s:
        if c in SMALL and ms:
            ms[-1] += c
        elif ('ぁ' <= c <= 'ゖ') or c == 'ー':
            ms.append(c)
        else:
            return None
    return ms


def has_redup(ms, minlen=2):
    """同じモーラ列（2 モーラ以上）がすぐ後ろに繰り返されるか（もこもこ・いやだいやだ）。"""
    if not ms:
        return 0
    n = len(ms)
    for L in range(minlen, n // 2 + 1):
        for i in range(0, n - 2 * L + 1):
            if ms[i:i + L] == ms[i + L:i + 2 * L]:
                return 1
    return 0


def script_class(t):
    kan = any('一' <= c <= '鿿' or c in '々' for c in t)
    kat = any('ァ' <= c <= 'ヺ' for c in t)
    hir = any('ぁ' <= c <= 'ゖ' for c in t)
    lat = any(c.isascii() and c.isalnum() for c in t) or any('０' <= c <= '９' or 'Ａ' <= c <= 'ｚ' for c in t)
    return dict(any_kanji=int(kan), any_katakana=int(kat), hira_only=int(hir and not (kan or kat or lat)),
                any_latin_digit=int(lat))


def sound_feats(yomi, surface=None):
    ms = morae(yomi) if yomi else None
    if ms is None:
        return None
    flat = ''.join(ms)
    d = dict(mora=len(ms),
             redup=has_redup(ms),
             p_sound=int(any(c in P_SOUND for c in flat)),
             voiced=int(any(c in VOICED for c in flat)),
             hatsuon=int('ん' in flat),
             sokuon=int('っ' in flat),
             choon_bar=int('ー' in flat or (surface is not None and 'ー' in surface)),
             p_rate=sum(c in P_SOUND for c in flat) / len(ms) if ms else 0,
             voiced_rate=sum(c in VOICED for c in flat) / len(ms) if ms else 0,
             special_rate=sum(m in ('ん', 'っ', 'ー') for m in ms) / len(ms) if ms else 0,
             first_mora=ms[0] if ms else '', last_mora=ms[-1] if ms else '')
    return d


# ---------------------------------------------------------------- statistics
def lchoose(n, k):
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def fisher_two_sided(a, b, c, d):
    """2x2 表 [[a,b],[c,d]] の両側 Fisher 検定 p 値。"""
    r1, r2, c1 = a + b, c + d, a + c
    n = r1 + r2
    lo, hi = max(0, c1 - r2), min(r1, c1)

    def lp(x):
        return lchoose(r1, x) + lchoose(r2, c1 - x) - lchoose(n, c1)
    p_obs = lp(a)
    tot = 0.0
    for x in range(lo, hi + 1):
        px = lp(x)
        if px <= p_obs + 1e-9:
            tot += math.exp(px)
    return min(1.0, tot)


def odds_ratio_ci(a, b, c, d):
    if 0 in (a, b, c, d):
        a, b, c, d = a + .5, b + .5, c + .5, d + .5
    orr = (a * d) / (b * c)
    se = math.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    return orr, math.exp(math.log(orr) - 1.96 * se), math.exp(math.log(orr) + 1.96 * se)


def boot_diff_prop(x, y, rng):
    nx, ny = len(x), len(y)
    diffs = []
    for _ in range(B):
        sx = sum(x[rng.randrange(nx)] for _ in range(nx)) / nx
        sy = sum(y[rng.randrange(ny)] for _ in range(ny)) / ny
        diffs.append(sx - sy)
    diffs.sort()
    return diffs[int(.025 * B)], diffs[int(.975 * B) - 1]


def boot_diff_stat(x, y, rng, stat=statistics.median):
    nx, ny = len(x), len(y)
    diffs = []
    for _ in range(B):
        sx = stat([x[rng.randrange(nx)] for _ in range(nx)])
        sy = stat([y[rng.randrange(ny)] for _ in range(ny)])
        diffs.append(sx - sy)
    diffs.sort()
    return diffs[int(.025 * B)], diffs[int(.975 * B) - 1]


def norm_sf(z):
    return 0.5 * math.erfc(z / math.sqrt(2))


def mann_whitney(x, y):
    allv = sorted([(v, 0) for v in x] + [(v, 1) for v in y])
    ranks = [0.0] * len(allv)
    i = 0
    ties = 0.0
    while i < len(allv):
        j = i
        while j + 1 < len(allv) and allv[j + 1][0] == allv[i][0]:
            j += 1
        r = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[k] = r
        t = j - i + 1
        ties += t ** 3 - t
        i = j + 1
    n1, n2 = len(x), len(y)
    r1 = sum(r for r, (v, g) in zip(ranks, allv) if g == 0)
    u1 = r1 - n1 * (n1 + 1) / 2
    mu = n1 * n2 / 2
    n = n1 + n2
    sd = math.sqrt(n1 * n2 / 12 * ((n + 1) - ties / (n * (n - 1))))
    z = (abs(u1 - mu) - 0.5) / sd if sd > 0 else 0
    p = 2 * norm_sf(z)
    cliff = 2 * u1 / (n1 * n2) - 1   # P(x>y) - P(x<y)
    return u1, min(1, p), cliff


def cmh(tables):
    """層ごとの 2x2 表 [(a,b,c,d), ...] から CMH 検定（連続補正つき）と MH オッズ比。"""
    num = den = 0.0
    sa = se = sv = 0.0
    for a, b, c, d in tables:
        n = a + b + c + d
        if n < 2:
            continue
        num += a * d / n
        den += b * c / n
        r1, r2, c1, c2 = a + b, c + d, a + c, b + d
        sa += a
        se += r1 * c1 / n
        sv += r1 * r2 * c1 * c2 / (n * n * (n - 1))
    or_mh = num / den if den > 0 else float('inf')
    if sv == 0:
        return or_mh, 1.0
    chi = (abs(sa - se) - 0.5) ** 2 / sv
    p = math.erfc(math.sqrt(chi / 2))
    return or_mh, p


def bh(ps):
    idx = sorted(range(len(ps)), key=lambda i: ps[i])
    m = len(ps)
    q = [0] * m
    prev = 1.0
    for rank, i in reversed(list(enumerate(idx, 1))):
        prev = min(prev, ps[i] * m / rank)
        q[i] = prev
    return q


# ---------------------------------------------------------------- load
def load(path):
    rows = list(csv.DictReader(open(path, encoding='utf-8')))
    for r in rows:
        sf = sound_feats(r['title_yomi'], r['title_main'])
        r['_sf'] = sf
        r.update(script_class(r['title_main']))
        if sf:
            for k, v in sf.items():
                r[k] = v
        nf = sound_feats(r['name_in_title_yomi'].split('・')[0]) if r.get('name_in_title_yomi') else None
        r['_nf'] = nf
        cf = sound_feats(r['main_char_yomi'].split('・')[0]) if r.get('main_char_yomi') else None
        r['_cf'] = cf
        r['no_particle'] = int(r.get('title_yomi', '').strip().count(' の ') > 0)
    return rows


BIN_AUTO = ['redup', 'p_sound', 'voiced', 'hatsuon', 'sokuon', 'choon_bar', 'any_kanji', 'any_katakana',
            'hira_only', 'any_latin_digit', 'no_particle']
BIN_MANUAL = ['has_name', 'name_only', 'has_inflected', 'is_sentence', 'is_question', 'is_utterance',
              'has_onomatopoeia', 'has_food', 'has_animal', 'has_person_word']
LABEL = dict(redup='反復形（2モーラ以上の繰り返し）', p_sound='半濁音（ぱ行）', voiced='濁音', hatsuon='撥音「ん」',
             sokuon='促音「っ」', choon_bar='長音符「ー」', any_kanji='漢字を含む', any_katakana='カタカナを含む',
             hira_only='ひらがなだけ', any_latin_digit='英字・数字を含む', no_particle='「〇〇の〇〇」（の で名詞をつなぐ）',
             has_name='キャラクター名を含む', name_only='キャラクター名だけ', has_inflected='動詞・形容詞・だ を含む',
             is_sentence='文の形（述語で終わる）', is_question='疑問の形', is_utterance='せりふ・呼びかけの形',
             has_onomatopoeia='擬音語・擬態語を含む', has_food='食べ物の語を含む', has_animal='動物の語を含む',
             has_person_word='人を指す語を含む（ぼく・おじいちゃん等）')


def fmt_p(p):
    return '<0.001' if p < 0.001 else f'{p:.3f}'


def compare(rows_h, rows_b, title, rng, out):
    out.append(f'\n### {title}（ヒット n={len(rows_h)} / 対照 n={len(rows_b)}）\n')
    if not rows_h or not rows_b:
        out.append('片方の群が空なので比較しない。')
        return {}
    # mora length
    xh = [r['mora'] for r in rows_h if r.get('mora') is not None]
    xb = [r['mora'] for r in rows_b if r.get('mora') is not None]
    u, p, cl = mann_whitney(xh, xb)
    lo, hi = boot_diff_stat(xh, xb, rng)
    out.append('| 量 | ヒット | 対照 | 差（ヒット−対照） | 95% CI | 効果量 | p |')
    out.append('|---|---|---|---|---|---|---|')
    out.append(f'| タイトルのモーラ数 中央値（平均） | {statistics.median(xh):g}（{statistics.mean(xh):.1f}） | '
               f'{statistics.median(xb):g}（{statistics.mean(xb):.1f}） | {statistics.median(xh) - statistics.median(xb):+g} | '
               f'[{lo:+g}, {hi:+g}] | Cliff δ={cl:+.2f} | {fmt_p(p)}（Mann-Whitney） |')
    for key, lab in [('p_rate', '半濁音モーラの割合（1モーラあたり）'), ('voiced_rate', '濁音モーラの割合'),
                     ('special_rate', '特殊拍（ん・っ・ー）の割合')]:
        a = [r[key] for r in rows_h if r.get('mora') is not None]
        b = [r[key] for r in rows_b if r.get('mora') is not None]
        u, p, cl = mann_whitney(a, b)
        lo, hi = boot_diff_stat(a, b, rng, statistics.mean)
        out.append(f'| {lab} 平均 | {statistics.mean(a):.3f} | {statistics.mean(b):.3f} | '
                   f'{statistics.mean(a) - statistics.mean(b):+.3f} | [{lo:+.3f}, {hi:+.3f}] | Cliff δ={cl:+.2f} | {fmt_p(p)} |')
    out.append('')
    out.append('| 特徴（あり の割合） | ヒット | 対照 | 差 [95% CI] | OR [95% CI] | Fisher p | BH q |')
    out.append('|---|---|---|---|---|---|---|')
    res = []
    for f in BIN_AUTO + BIN_MANUAL:
        a = [int(r[f]) for r in rows_h if str(r.get(f, '')).strip() not in ('', 'None')]
        b = [int(r[f]) for r in rows_b if str(r.get(f, '')).strip() not in ('', 'None')]
        if not a or not b:
            continue
        A, C = sum(a), sum(b)
        Bn, D = len(a) - A, len(b) - C
        p = fisher_two_sided(A, Bn, C, D)
        orr, olo, ohi = odds_ratio_ci(A, Bn, C, D)
        lo, hi = boot_diff_prop(a, b, rng)
        res.append([f, A, len(a), C, len(b), A / len(a) - C / len(b), lo, hi, orr, olo, ohi, p])
    qs = bh([r[-1] for r in res])
    for r, q in zip(res, qs):
        f, A, na, C, nb, dlt, lo, hi, orr, olo, ohi, p = r
        mark = ' **' if q < 0.05 else ''
        out.append(f'| {LABEL[f]} | {A}/{na}（{A / na:.0%}） | {C}/{nb}（{C / nb:.0%}） | {dlt:+.0%} [{lo:+.0%}, {hi:+.0%}] | '
                   f'{orr:.2f} [{olo:.2f}, {ohi:.2f}] | {fmt_p(p)} | {q:.3f}{mark} |')
    return {r[0]: r for r in res}


def cmh_table(rows, strata, out):
    out.append('\n### 時代で層別した比較（Cochran-Mantel-Haenszel）\n')
    out.append('層: 古い層＝ミリオンセラー vs 1966/1972/1978/1985 年刊の対照、新しい層＝MOE 上位 vs 2009〜2024 年刊の対照。\n')
    out.append('| 特徴 | 古い層 ヒット / 対照 | 新しい層 ヒット / 対照 | MH オッズ比 | CMH p | BH q |')
    out.append('|---|---|---|---|---|---|')
    res = []
    for f in BIN_AUTO + BIN_MANUAL:
        tabs = []
        cells = []
        for s in strata:
            h = [int(r[f]) for r in rows if r['stratum'] == s and r['group'] == 'hit' and str(r.get(f, '')) not in ('', 'None')]
            b = [int(r[f]) for r in rows if r['stratum'] == s and r['group'] == 'baseline' and str(r.get(f, '')) not in ('', 'None')]
            if not h or not b:
                continue
            tabs.append((sum(h), len(h) - sum(h), sum(b), len(b) - sum(b)))
            cells.append(f'{sum(h) / len(h):.0%} / {sum(b) / len(b):.0%}')
        if len(tabs) < 2:
            continue
        orr, p = cmh(tabs)
        res.append((f, cells, orr, p))
    qs = bh([r[3] for r in res])
    for (f, cells, orr, p), q in zip(res, qs):
        mark = ' **' if q < 0.05 else ''
        out.append(f'| {LABEL[f]} | {cells[0]} | {cells[1]} | {orr:.2f} | {fmt_p(p)} | {q:.3f}{mark} |')
    # mora by stratum
    out.append('')
    out.append('| 層 | ヒット モーラ数 中央値（平均, n） | 対照 中央値（平均, n） | Cliff δ | Mann-Whitney p |')
    out.append('|---|---|---|---|---|')
    for s in strata:
        h = [r['mora'] for r in rows if r['stratum'] == s and r['group'] == 'hit' and r.get('mora') is not None]
        b = [r['mora'] for r in rows if r['stratum'] == s and r['group'] == 'baseline' and r.get('mora') is not None]
        if not h or not b:
            continue
        u, p, cl = mann_whitney(h, b)
        out.append(f'| {s} | {statistics.median(h):g}（{statistics.mean(h):.1f}, {len(h)}） | '
                   f'{statistics.median(b):g}（{statistics.mean(b):.1f}, {len(b)}） | {cl:+.2f} | {fmt_p(p)} |')


def name_block(rows_h, rows_b, out, rng, title):
    out.append(f'\n### {title}\n')
    nh = [r['_nf'] for r in rows_h if r['_nf']]
    nb = [r['_nf'] for r in rows_b if r['_nf']]
    out.append(f'名前を含むタイトル: ヒット {len(nh)} / 対照 {len(nb)}\n')
    if len(nh) < 3 or len(nb) < 3:
        out.append('件数が少なすぎるので比較しない。')
        return
    a = [x['mora'] for x in nh]
    b = [x['mora'] for x in nb]
    u, p, cl = mann_whitney(a, b)
    out.append('| 量 | ヒット | 対照 | 効果量 / p |')
    out.append('|---|---|---|---|')
    out.append(f'| 名前のモーラ数 中央値（平均） | {statistics.median(a):g}（{statistics.mean(a):.1f}） | '
               f'{statistics.median(b):g}（{statistics.mean(b):.1f}） | δ={cl:+.2f}, p={fmt_p(p)} |')
    for f in ['redup', 'p_sound', 'voiced', 'hatsuon', 'sokuon', 'choon_bar']:
        A = sum(x[f] for x in nh)
        C = sum(x[f] for x in nb)
        p = fisher_two_sided(A, len(nh) - A, C, len(nb) - C)
        out.append(f'| {LABEL[f]} | {A}/{len(nh)}（{A / len(nh):.0%}） | {C}/{len(nb)}（{C / len(nb):.0%}） | Fisher p={fmt_p(p)} |')
    for suf in ['ちゃん', 'くん', 'さん']:
        A = sum(1 for r in rows_h if r['_nf'] and r['name_in_title_yomi'].split('・')[0].endswith(suf))
        C = sum(1 for r in rows_b if r['_nf'] and r['name_in_title_yomi'].split('・')[0].endswith(suf))
        p = fisher_two_sided(A, len(nh) - A, C, len(nb) - C)
        out.append(f'| 「〜{suf}」で終わる | {A}/{len(nh)} | {C}/{len(nb)} | Fisher p={fmt_p(p)} |')
    # 事後に気づいた比較（探索的）: ちゃん・くん・さん のどれかで終わる名前
    A = sum(1 for r in rows_h if r['_nf'] and r['name_in_title_yomi'].split('・')[0].endswith(('ちゃん', 'くん', 'さん')))
    C = sum(1 for r in rows_b if r['_nf'] and r['name_in_title_yomi'].split('・')[0].endswith(('ちゃん', 'くん', 'さん')))
    p = fisher_two_sided(A, len(nh) - A, C, len(nb) - C)
    out.append(f'| ちゃん・くん・さん のどれかで終わる（事後の比較） | {A}/{len(nh)} | {C}/{len(nb)} | Fisher p={fmt_p(p)} |')
    uh = {r['name_in_title_yomi']: r['_nf'] for r in rows_h if r['_nf']}
    ub = {r['name_in_title_yomi']: r['_nf'] for r in rows_b if r['_nf']}
    A = sum(x['voiced'] for x in uh.values())
    C = sum(x['voiced'] for x in ub.values())
    p = fisher_two_sided(A, len(uh) - A, C, len(ub) - C)
    out.append(f'| 濁音（同じ名前を1つにまとめた場合） | {A}/{len(uh)} | {C}/{len(ub)} | Fisher p={fmt_p(p)} |')
    for lab, rs in [('ヒット', rows_h), ('対照', rows_b)]:
        names = [r['name_in_title_yomi'] for r in rs if r['_nf']]
        out.append(f'\n- {lab}の名前（読み）: ' + '、'.join(names))


def resample_cluster(rows_h, rows_b, out, rng, reps=1000):
    """A2 は「リストで最初に出てくる1冊」を選ぶので、どの1冊を選ぶかで結果が動く。
    作者ごとにランダムに1冊選ぶのを reps 回くり返し、結果の散らばりを見る。"""
    by = defaultdict(list)
    for r in rows_h:
        by[r['cluster']].append(r)
    feats = ['redup', 'p_sound', 'hatsuon', 'choon_bar', 'no_particle', 'is_sentence', 'has_food']
    bm = [r['mora'] for r in rows_b]
    deltas, psig, diffs = [], 0, defaultdict(list)
    for _ in range(reps):
        pick = [rng.choice(v) for v in by.values()]
        _, p, cl = mann_whitney([r['mora'] for r in pick], bm)
        deltas.append(cl)
        psig += p < 0.05
        for f in feats:
            diffs[f].append(sum(int(r[f]) for r in pick) / len(pick) - sum(int(r[f]) for r in rows_b) / len(rows_b))
    deltas.sort()
    q = lambda xs, a: xs[int(a * (len(xs) - 1))]
    out.append(f'\n### A3. 感度分析: 作者ごとにランダムに1冊選ぶのを {reps} 回（ヒット n={len(by)} / 対照 n={len(rows_b)}）\n')
    out.append('選び方による散らばり（2.5% / 中央 / 97.5% 点）。信頼区間ではない。\n')
    out.append('| 量 | 2.5% | 中央 | 97.5% | 備考 |')
    out.append('|---|---|---|---|---|')
    out.append(f'| モーラ数の Cliff δ | {q(deltas, .025):+.2f} | {q(deltas, .5):+.2f} | {q(deltas, .975):+.2f} | '
               f'Mann-Whitney p<0.05 になった割合 {psig / reps:.0%} |')
    for f in feats:
        d = sorted(diffs[f])
        out.append(f'| {LABEL[f]} の割合の差 | {q(d, .025):+.0%} | {q(d, .5):+.0%} | {q(d, .975):+.0%} | |')


def describe(rows, out):
    out.append('\n### 並べて見える型（記述）\n')
    for g, lab in [('hit', 'ヒット'), ('baseline', '対照')]:
        rs = [r for r in rows if r['group'] == g and r.get('mora') is not None]
        fm = Counter(r['first_mora'] for r in rs).most_common(6)
        lm = Counter(r['last_mora'] for r in rs).most_common(6)
        pform = Counter(r['title_protagonist'] for r in rs).most_common()
        out.append(f'- {lab}: 先頭モーラ上位 {fm} / 末尾モーラ上位 {lm}')
        out.append(f'- {lab}: タイトルから読める主人公の種類 {pform}')


def main():
    rows = load(PATH)
    rng = random.Random(SEED)
    jp = [r for r in rows if r['translated'] == '0']
    H = [r for r in jp if r['group'] == 'hit']
    Bs = [r for r in jp if r['group'] == 'baseline']
    out = ['# 分析結果（analyze_titles.py の出力）', f'入力: {os.path.basename(PATH)} / 行数 {len(rows)}（日本の創作 {len(jp)}）']
    bad = [r['id'] for r in rows if r['_sf'] is None]
    if bad:
        out.append(f'読みからモーラを数えられなかった行: {bad}')
    MOE = [r for r in H if r['subgroup'] == 'moe']
    MIL = [r for r in H if r['subgroup'] == 'million']

    def one_per_cluster(rs):
        seen, res = set(), []
        for r in rs:
            if r['cluster'] in seen:
                continue
            seen.add(r['cluster'])
            res.append(r)
        return res
    out.append('\n## A. 主比較（時代をそろえた比較）')
    compare(MOE, Bs, 'A1. MOE 絵本屋さん大賞 1〜3位（2008〜2025）vs 対照（NDL 無作為抽出 2009〜2024 年刊）', rng, out)
    compare(one_per_cluster(MOE), Bs, 'A2. 感度分析: A1 のヒットを作者ごとに1冊に絞る', rng, out)
    resample_cluster(MOE, Bs, out, rng)
    out.append('\n## B. 時代がずれた比較（参考。時代の差と区別できない）')
    compare(MIL, Bs, 'B1. ミリオンセラー（初版 1959〜2008）vs 対照（2009〜2024 年刊）', rng, out)
    compare(one_per_cluster(MIL), Bs, 'B2. 感度分析: B1 のヒットを作者ごとに1冊に絞る', rng, out)
    compare(H, Bs, 'B3. ヒット全体 vs 対照', rng, out)
    out.append('\n## C. 時代の効きを測る（ヒットどうし・対照どうし）')
    compare(MIL, MOE, 'C1. ミリオンセラー vs MOE 上位（左をヒット欄、右を対照欄に表示）', rng, out)
    early = [r for r in Bs if r['first_pub_year'] in ('2009', '2013')]
    late = [r for r in Bs if r['first_pub_year'] in ('2021', '2024')]
    compare(early, late, 'C2. 対照の中の時代差: 2009・2013 年刊 vs 2021・2024 年刊（左をヒット欄に表示）', rng, out)
    # translated hits vs JP hits (descriptive)
    T = [r for r in rows if r['translated'] == '1' and r['group'] == 'hit']
    if T:
        out.append('\n## D. 参考')
        compare(T, MIL, 'D1. 翻訳のミリオンセラー vs 日本の創作のミリオンセラー（左をヒット欄に表示）', rng, out)
    out.append('\n## E. 名前')
    name_block(MOE, Bs, out, rng, 'E1. タイトル中のキャラクター名: MOE 上位 vs 対照')
    name_block(H, Bs, out, rng, 'E2. タイトル中のキャラクター名: ヒット全体 vs 対照（時代がずれる）')
    describe(jp, out)
    # main character names of hits (descriptive)
    cf = [r for r in H if r['_cf']]
    out.append(f'\n### ヒット作の主人公名（名前のある {len(cf)} 作、記述のみ）\n')
    ms = [r['_cf']['mora'] for r in cf]
    out.append(f'- モーラ数: 中央値 {statistics.median(ms):g}、分布 {sorted(Counter(ms).items())}')
    for f in ['redup', 'p_sound', 'voiced', 'hatsuon', 'sokuon', 'choon_bar']:
        A = sum(r['_cf'][f] for r in cf)
        out.append(f'- {LABEL[f]}: {A}/{len(cf)}')
    suf = Counter()
    for r in cf:
        y = r['main_char_yomi'].split('・')[0]
        for s in ['ちゃん', 'くん', 'さん', 'たろう']:
            if y.endswith(s):
                suf[s] += 1
    out.append(f'- 接尾辞: {dict(suf)}')
    out.append('- 一覧（読み）: ' + '、'.join(f"{r['main_char_yomi']}（{r['subgroup']}）" for r in cf))
    print('\n'.join(out))


if __name__ == '__main__':
    main()
