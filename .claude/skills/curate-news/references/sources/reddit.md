# Reddit

- **ソースID**: reddit
- **TTL**: 12時間
- **説明**: 世界最大のフォーラム型SNS。サブレディットごとに専門コミュニティがある

## 仕様リンク

- https://www.reddit.com/wiki/rss/

## カテゴリとフィードURL

| カテゴリ | フィードURL | 含まれるトピック |
|---------|-----------|----------------|
| programming | `https://www.reddit.com/r/programming/hot/.rss` | プログラミング全般 |
| swift | `https://www.reddit.com/r/swift/hot/.rss` | Swift言語、iOS開発 |
| MachineLearning | `https://www.reddit.com/r/MachineLearning/hot/.rss` | 機械学習、AI研究 |
| devops | `https://www.reddit.com/r/devops/hot/.rss` | DevOps、CI/CD、インフラ |
| ExperiencedDevs | `https://www.reddit.com/r/ExperiencedDevs/hot/.rss` | シニアエンジニア向け議論 |

## フィード形式と取得上の注意

- Atom 形式（RSS 2.0 ではない）
- **User-Agent ヘッダが必須**（汎用UA `curl` だとレート制限が厳しい）。ブラウザUAを指定する:
  ```
  curl -s -H "User-Agent: Mozilla/5.0" '{フィードURL}'
  ```
- 非認証で10リクエスト/分の制限あり。キャッシュを活用すること
- スコア（upvote数）はAtomフィードに含まれない
- **publish-pages のプロファイル並列実行では共倒れで429になりやすい。** 同日1回目でキャッシュが揃って切れているタイミングだと、5プロファイル分の subagent が同時に reddit 系カテゴリへ新規リクエストを送り、`fetch_feeds.py` のロックはカテゴリ単位のため上記10リクエスト/分の制限に複数 subagent がまとめて引っかかる（実測 2026-09-27: 5プロファイル並列実行で reddit/swift・reddit/programming・reddit-MachineLearning が429で失敗）。この状況で本ファイルの取得失敗時fallback（UA変更してcurl再試行）を試みても、この実行環境のエージェントプロキシが reddit.com への直接アクセスを403で弾いて空振りに終わる（実測: 2subagentとも再試行が403）。無理に取りに行かず、そのカテゴリは今回は取得断念として他ソースの候補で埋めれば十分
- **404 も 429 と同じ扱いにする（再試行せず他ソースで埋める）。** 同じ URL の応答が 429 と 404 で入れ替わるので、1回の 404 からフィード URL の誤りとは決めない（実測 2026-12-22: MachineLearning は朝の並列実行で 429、再試行と約15分後の単独取得で 404。swift は両方とも 404、programming は両方とも 429。404 の原因は未確認）。別の日の単独取得でも入れ替わりは続き（実測 2026-12-26: swift は朝の並列実行で 404、約10分後の単独取得で 429。programming と MachineLearning は単独でも 404）、同じ URL を curl で引くと 403 になる。404 が続いてもサブレディットの URL は疑わない
- **Reddit の項目は 2026-11-17 の投稿を最後に載っていない**（2026-12-26 に `_posts/` で確認。それまでは通算223本）。取得できないのは一時的な混雑だけではないとみられる（原因は未確認）。Reddit の枠は最初から他ソースで埋めるつもりで候補を集める

## フィールドマッピング

| ソースのフィールド | キャッシュのフィールド | 備考 |
|---|---|---|
| `title` | title | |
| `link[@rel="alternate"]` | url | Atom形式のリンク |
| `updated` | published_at | ISO 8601形式 |
| `author > name` | meta.author | |
| `content` | description | HTML含む場合あり、テキスト抽出推奨 |

## 表示名

`Reddit`

## 読者向け属性

記事リストで読者に事前提示する情報。リンクを開く前に「読めるかどうか」が分かるようにする。

- **リンク先の言語**: 英語
- **購読**: 無料
- **補足**: リンク先はスレッドまたは外部サイト。ほぼ英語
- **記事ドメイン**: reddit.com

## 利用条件

- **AI利用**: 可（規定なし）
- **商用利用（課金）**: 不可（書面合意なき商用利用を禁止）
- **広告掲載での利用**: 不可（同上）
- **義務**: Data API 利用時は Reddit 指定の帰属表示
- **制約**: robots.txt が全面 Disallow で自動取得の許諾根拠が曖昧（要判断）。UGC の改変禁止（表示整形を除く）
- **根拠**: https://redditinc.com/policies/user-agreement （確認日 2026-08-28）

## 実装

[`feed_sources/reddit.py`](../../scripts/feed_sources/reddit.py)
