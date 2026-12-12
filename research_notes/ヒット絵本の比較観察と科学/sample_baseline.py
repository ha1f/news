#!/usr/bin/env python3
"""対照群（ふつうの絵本）を国立国会図書館サーチ SRU から再現可能な規則で抜き出す。

規則（売上を一切見ない）:
  母集団 = NDL 所蔵の図書で、国立国会図書館分類 NDLC が Y17「絵本（低学年および幼児用）」のもの
           （翻訳絵本は Y18 に分かれる。https://www.ndl.go.jp/file/data/catstandards/classification_subject/ndlc/ndlc_y.pdf）
  対象年月 = 2009・2013・2017・2021・2024 年の 3・7・11 月刊（書誌の出版年月がその月のもの）
  古い時代（1960〜80 年代）の対照は作れなかった: 年単位で Y17 を引くと先頭 500 件がペルシア語などの外国語児童書と
  「児童図書」という仮タイトルの簡易書誌で埋まり（1966 年: 500 件中、日本語の題の読みがあるのは 4 件）、NOT 演算子も
  言語指定も SRU が受け付けない。OpenSearch の NDC 726.6 で引くと件数は少なく（1972 年 20 件）、後年の刷を記録した
  書誌（＝売れ続けた本）に偏る。OLD は空にしてある（fetch_old の試行コードは残す）。
  除外     = 読みなし / 日本語でない / 翻訳・翻案（責任表示に「訳」）/ 新装版・改訂版・復刊・大型版など /
             刷次つきで初版が別年 / キャラクター商品（ディズニー・アニメ等の版権物と、ヒット群のシリーズ）/
             セット・全集・ぬりえ / 自費出版系の版元・著者の個人出版・図書館や団体など商業出版でない発行者 /
             新しい層で ISBN なし
  抽出     = 除外後の候補を sha1(seed:書誌URI) の昇順に並べ、年ごとに先頭から 20 件。
             手作業で除外した 9 件（MANUAL_EXCLUDE: 外国の昔話の再話・旧作の再刊・版権物・アンソロジー）は繰り上げ
  実行結果（2026-12-12）: 候補数 2009 年 190 / 2013 年 160 / 2017 年 231 / 2021 年 233 / 2024 年 230

SRU は 1 クエリで先頭 500 件までしか返さない（startRecord=501 以降は不正なクエリ扱い）。月単位のクエリにしたのは
このためで、今回の 15 クエリはすべて 500 件未満だった。fetch() には 500 件を超えたとき出版者で分割する処理を書いたが、
NDL SRU は NOT を受け付けない（illegal query syntax）ので、その処理は実際には使えない。500 件を超えたら警告を見て
月をさらに分けること。

使い方:
  python3 sample_baseline.py fetch  FRAMEDIR     # NDL から取得（遅い: 1 回 20〜60 秒、429 で再試行）
  python3 sample_baseline.py sample FRAMEDIR     # 抽出結果を標準出力に CSV で出す
"""
import hashlib, json, os, random, re, sys, time, urllib.parse, urllib.request

BASE = ('https://ndlsearch.ndl.go.jp/api/sru?operation=searchRetrieve&version=1.2'
        '&recordSchema=dcndl&recordPacking=xml')
RECENT = {2009: [3, 7, 11], 2013: [3, 7, 11], 2017: [3, 7, 11], 2021: [3, 7, 11], 2024: [3, 7, 11]}
OLD = []          # 試したが使えなかった: [1966, 1972, 1978, 1985]
K_RECENT, K_OLD = 20, 12
SEED = 20261212
SPLIT_PUBS = ['小学館', '講談社', 'ひかりのくに', 'フレーベル館', '学研', '偕成社', 'チャイルド本社',
              '世界文化社', '金の星社', 'ポプラ社', '岩崎書店', '福音館書店']


def get(url, tries=10, wait=10):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'research-script/0.1'})
            data = urllib.request.urlopen(req, timeout=120).read().decode('utf-8')
            if '<code>429</code>' in data[:500]:
                raise Exception('429')
            return data
        except Exception as e:  # noqa
            sys.stderr.write(f'  retry{k} {e}\n')
            time.sleep(wait * (k + 1))
    raise SystemExit('failed ' + url)


def parse(xml):
    recs = []
    for r in re.findall(r'<recordData>(.*?)</recordData>', xml, re.S):
        r = r.replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"').replace('&amp;', '&')

        def all_(p):
            return [re.sub(r'\s+', ' ', x).strip() for x in re.findall(p, r, re.S)]
        recs.append(dict(
            uri=all_(r'<dcndl:BibAdminResource rdf:about="([^"]+)"')[:1],
            title=all_(r'<dcterms:title>(.*?)</dcterms:title>')[:1],
            yomi=all_(r'<dc:title>\s*<rdf:Description>\s*<rdf:value>.*?</rdf:value>\s*'
                      r'<dcndl:transcription>(.*?)</dcndl:transcription>')[:1],
            creators=all_(r'<dc:creator>(.*?)</dc:creator>'),
            publisher=all_(r'<dcterms:publisher>.*?<foaf:name>(.*?)</foaf:name>')[:1],
            issued=all_(r'<dcterms:issued[^>]*>(.*?)</dcterms:issued>')[:1],
            date=all_(r'<dcterms:date>(.*?)</dcterms:date>')[:1],
            extent=all_(r'<dcterms:extent>(.*?)</dcterms:extent>')[:1],
            isbn=all_(r'<dcterms:identifier rdf:datatype="http://ndl.go.jp/dcndl/terms/ISBN">(.*?)</')[:1],
            ndlc=all_(r'ndlc/([A-Z0-9]+)"'),
            edition=all_(r'<dcndl:edition>(.*?)</dcndl:edition>')[:1],
            series=all_(r'<dcndl:seriesTitle>.*?<rdf:value>(.*?)</rdf:value>')[:2],
            lang=all_(r'<dcterms:language rdf:datatype="http://purl.org/dc/terms/ISO639-2">(.*?)</')))
    return recs


def count(q):
    xml = get(BASE + '&maximumRecords=1&startRecord=1&query=' + urllib.parse.quote(q))
    m = re.search(r'<numberOfRecords>(\d+)', xml)
    return int(m.group(1)) if m else -1


def fetch_le500(q, n):
    # 実測: startRecord=500 以降のページは返らない。1 クエリで取れるのは先頭 500 件まで
    xml = get(BASE + '&maximumRecords=500&startRecord=1&query=' + urllib.parse.quote(q))
    time.sleep(3)
    return parse(xml)


def collect(q, pubs, log):
    n = count(q)
    log.append((q, n))
    if n <= 500:
        return fetch_le500(q, n)
    p = pubs[0]
    return collect(q + f' AND publisher="{p}"', [], log) + collect(q + f' NOT publisher="{p}"', pubs[1:], log)


def fetch(outdir):
    os.makedirs(outdir, exist_ok=True)
    jobs = [(y, m) for y, ms in RECENT.items() for m in ms] + [(y, None) for y in OLD]
    for y, m in jobs:
        fn = os.path.join(outdir, f'Y17_{y}_{m:02d}.json' if m else f'Y17_{y}.json')
        if os.path.exists(fn):
            continue
        span = f'{y}-{m:02d}' if m else f'{y}'
        q = f'ndlc="Y17" AND from="{span}" AND until="{span}" AND dpid="iss-ndl-opac"'
        log = []
        recs = collect(q, SPLIT_PUBS, log)
        json.dump(dict(query=q, n=log[0][1], log=log, records=recs), open(fn, 'w'), ensure_ascii=False)
        print(fn, log[0][1], len(recs), flush=True)


TIEIN = re.compile(r'ディズニー|Disney|ポケモン|ポケットモンスター|プリキュア|仮面ライダー|戦隊|トーマス|アナと雪|ミッキー|'
                   r'ドラえもん|しまじろう|アンパンマン|それいけ|ウルトラマン|ハローキティ|キティ|すみっコ|リラックマ|'
                   r'ミニオン|スヌーピー|ムーミン|くまのプーさん|ピーター・?ラビット|トミカ|プラレール|妖怪ウォッチ|'
                   r'おかあさんといっしょ|いないいないばあっ|NHK|映画|アニメ|ジブリ|トトロ|サンリオ|シナモロール|マリオ|'
                   r'ちびまる子|クレヨンしんちゃん|鬼滅|ONE PIECE|名探偵コナン|おしりたんてい|シナモン|テレビ絵本|ジュエルペット|'
                   r'アイカツ|たまごっち|ちいかわ|ノンタン|ぐりとぐら|パンどろぼう|ノラネコぐんだん|だるまさん')
REPRINT = re.compile(r'新装|改訂|改版|復刊|復刻|新版|普及版|愛蔵|ボードブック|第\d+版|特装|ミニ版|大型版|ワイド版|'
                     r'大きな絵本|大きなえほん|ビッグブック|大型絵本|大型えほん')
# 自費出版・共同出版の版元（商業流通の新刊と性格が違うので除く）
VANITY = re.compile(r'文芸社|日本文学館|幻冬舎メディアコンサルティング|幻冬舎ルネッサンス|東京図書出版|風詠社|22世紀アート|'
                    r'牧歌舎|パレード|日本橋出版|ブイツーソリューション|デザインエッグ|みらいパブリッシング|'
                    r'新風舎|碧天舎|郁朋社|近代文芸社|リーブル出版|石田製本|ニコモ|三恵社')
SETS = re.compile(r'全集|セット|全\d+巻|ぬりえ|シール|ドリル')


MANUAL_EXCLUDE = {
    'https://ndlsearch.ndl.go.jp/books/R100000002-I000010056530': '外国の昔話（グリム「赤ずきん」）の再話',
    'https://ndlsearch.ndl.go.jp/books/R100000002-I024680257': 'シリーズ「やなせたかしメルヘン図書館」から旧作の再刊と判断',
    'https://ndlsearch.ndl.go.jp/books/R100000002-I024920043': '外国の昔話（チベット民話）の再話',
    'https://ndlsearch.ndl.go.jp/books/R100000002-I024680256': 'シリーズ「やなせたかしメルヘン図書館」から旧作の再刊と判断',
    'https://ndlsearch.ndl.go.jp/books/R100000002-I028628214': '版権キャラクター（チャギントン）',
    'https://ndlsearch.ndl.go.jp/books/R100000002-I031725714': '複数作家の作品を集めた大型本（アンソロジー）',
    'https://ndlsearch.ndl.go.jp/books/R100000002-I031478106': '複数作家の作品を集めた大型本（アンソロジー）',
    'https://ndlsearch.ndl.go.jp/books/R100000002-I031526241': '版権ブランド（うんこドリルの「うんこBooks」）',
    'https://ndlsearch.ndl.go.jp/books/R100000002-I033361130': '外国の昔話（ペルー）の再話',
}


def eligible(r, year, month):
    why = []
    title = (r['title'] or [''])[0]
    yomi = (r['yomi'] or [''])[0]
    if not yomi:
        why.append('読みなし')
    cre = ' '.join(r['creators'])
    if re.search(r'訳|やく(?:\s|$|・)|翻案|原作', cre):
        why.append('翻訳・翻案')
    blob = title + ' ' + ' '.join(r['series']) + ' ' + cre + ' ' + ' '.join(r['edition'])
    if REPRINT.search(' '.join(r['edition']) + ' ' + title + ' ' + ' '.join(r['series'])):
        why.append('新装・復刊など')
    d = (r['date'] or r['issued'] or [''])[0]
    if '刷' in d or not d.startswith(str(year)) and not d.startswith('[' + str(year)):
        why.append('初版が別年')
    if month is not None:
        if not re.match(rf'^\[?{year}\.0?{month}\b', d):
            why.append('月が違う/月なし')
        if not r['isbn']:
            why.append('ISBNなし')
    if TIEIN.search(blob):
        why.append('版権キャラクター')
    if SETS.search(title):
        why.append('セット・ぬりえ等')
    pub = (r['publisher'] or [''])[0]
    if r.get('lang') and 'jpn' not in r['lang']:
        why.append('日本語でない')
    if VANITY.search(pub):
        why.append('自費出版系の版元')
    if pub and any(pub.replace(' ', '') in c.replace(' ', '') for c in r['creators']):
        why.append('著者の個人出版')
    if re.search(r'図書館|絵本館|市役所|町役場|協議会|組合|協会|財団|委員会|運動|保育園|幼稚園|学校|NPO|法人', pub):
        why.append('商業出版でない発行者')
    return why


def sample(framedir):
    import csv
    w = csv.writer(sys.stdout)
    w.writerow(['year', 'month', 'rank', 'uri', 'title', 'yomi', 'creators', 'publisher', 'date', 'extent', 'isbn',
                'series', 'frame_n', 'eligible_n', 'manual_exclude'])
    stats = []
    groups = [(y, RECENT[y]) for y in RECENT] + [(y, None) for y in OLD]
    for y, months in groups:
        cands = {}
        total = 0
        if months:
            for m in months:
                d = json.load(open(os.path.join(framedir, f'Y17_{y}_{m:02d}.json')))
                total += len(d['records'])
                for r in d['records']:
                    if r['uri'] and not eligible(r, y, m):
                        cands[r['uri'][0]] = (m, r)
        else:
            d = json.load(open(os.path.join(framedir, f'Y17_{y}.json')))
            total = len(d['records'])
            for r in d['records']:
                if r['uri'] and not eligible(r, y, None):
                    cands[r['uri'][0]] = (None, r)
        # 抽出順: 書誌 URI と seed のハッシュ値の昇順（規則を足しても他の本の順位が動かない）
        keys = sorted(cands, key=lambda u: hashlib.sha1(f'{SEED}:{u}'.encode()).hexdigest())
        k = K_RECENT if months else K_OLD
        stats.append((y, total, len(keys)))
        for i, key in enumerate(keys[:k * 3]):   # 予備も出す（手作業の除外で繰り上げるため）
            m, r = cands[key]
            w.writerow([y, m or '', i + 1, key, r['title'][0], r['yomi'][0], ' / '.join(r['creators']),
                        (r['publisher'] or [''])[0], (r['date'] or r['issued'] or [''])[0], (r['extent'] or [''])[0],
                        (r['isbn'] or [''])[0], ' / '.join(r['series']), total, len(keys), MANUAL_EXCLUDE.get(key, '')])
    sys.stderr.write('frame sizes (year, fetched records, eligible): %s\n' % stats)


if __name__ == '__main__':
    if sys.argv[1] == 'fetch':
        fetch(sys.argv[2])
    else:
        sample(sys.argv[2])
