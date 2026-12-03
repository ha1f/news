---
layout: post
title: "Hugging Face にマルウェア入り GGUF、DL は2428回（ソフトウェアエンジニア）"
date: 2026-11-29
profile: engineer
tags: [AI, 開発, セキュリティ, デザイン]
serendipity: [10]
follow_ups: {6: 5}
article_tags:
  - [AI, 開発]
  - [AI, セキュリティ]
  - [開発]
  - [AI, 開発]
  - [AI, 開発]
  - [開発]
  - [開発]
  - [開発]
  - [開発]
  - [デザイン]
---

Hugging Face の公開モデル327万件を走査したら、マルウェア入りの GGUF が5件、ダウンロードは2428回。指示文の書き方ひとつで Claude Code の手数が変わるという実験も話題を集め、AI を道具として信じる前提が問われた週末です。足元では GitHub Actions の lockfile、PostgreSQL 19 の実測、XCUITest の高速化と、手を動かす人向けの検証記事がそろいました。

1. [作業の説明を変えると Claude Code の働き方は変わるか](https://xinyadu.github.io/blog/claude-code-sabotage.html) (HN・英語)<br>
   GPU カーネル最適化と nanoGPT のバグ修正で指示文だけを変え、手数と実行時間の増え方を比べた予備実験

2. [Hugging Face にマルウェア入り GGUF、2428回ダウンロード](https://malspark.com/blog/malicious-gguf-models-hugging-face/) (はてブ)<br>
   Malspark の調査で、Mir2k という攻撃者がファイル末尾にリモート操作型トロイを隠し、チャットテンプレートで展開させていた

3. [GitHub Actions の lockfile、workflow とずれたら何が起きるか](https://blog.re-taro.dev/p/01M7MSE6RTX3ZBPPK94XZC6ZZW/) (はてブ)<br>
   gh actions-lock が作る actions.lock を、検証用リポジトリでわざと定義とずらして挙動を確かめた記録

4. [Reddit や X を横断して直近30日を調べるエージェント用スキル「last30days」](https://github.com/mvanhorn/last30days-skill) (GitHub Trending・英語)<br>
   Claude Code のプラグインのほか、Codex や Cursor など50超の Agent Skills 対応環境に1コマンドで入る

5. [Microsoft の「Azure AI Gateway」が単独サービスとして正式版に](https://www.infoq.com/news/2026/11/azure-ai-gateway-ga/) (InfoQ・英語)<br>
   各社のモデルと MCP ツールへのアクセスを一元管理し、月1万リクエストまで無料、課金は2027年1月から

6. [PostgreSQL 18 から 19 に上げると何が速くなるか](https://rishigoomar.com/postgresql-19-what-changes-when-you-upgrade-from-18) (HN・英語)<br>
   続報（11/21掲載）。外部キー付きの10万行挿入が41%速くなり、NOT IN の検索も約25%縮んだという実測

7. [XCUITest の UI テストを遅くする2つの落とし穴](https://zenn.dev/hma2moto/articles/xcuitest-slow-queries-and-waits) (Zenn)<br>
   要素を読むたびのアプリへの問い合わせを app.snapshot() 1回にまとめるなどして、テスト時間を約8分の1に

8. [Swift の min(1, NaN) は 1 を返す、0÷0 が「負担100%」に](https://zenn.dev/shinsei99/articles/zero-life-became-full-burden) (Zenn)<br>
   退去立会いアプリで耐用年数0年の行を通すと、入居者負担の上限が満額になってしまった原因の追い方

9. [Apple Silicon で Windows ゲームを動かす OSS「Highball」](https://github.com/gauthierpiarrette/highball) (GitHub Trending・英語)<br>
   Wine や D3DMetal の設定を代行し、どのゲームが動くかを CC0 の互換性データベースで先に確かめられる

10. [実際の発着をそのまま映す、小さなサンフランシスコ国際空港](https://tinysfo.com/) (HN・英語)<br>
   本物の便が着陸してゲートまで地上走行し、湾の霧の中を離陸していく様子をブラウザで眺められる
