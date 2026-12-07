---
layout: post
title: "暗号の弱点で AI 2社が共同声明、Google は ABFS を OSS 化（ソフトウェアエンジニア）"
date: 2026-12-06
profile: engineer
tags: [AI, 開発, セキュリティ, 社会]
serendipity: [10]
follow_ups: {1: 1}
shared_with_main: {1: 1}
article_tags:
  - [AI, セキュリティ]
  - [AI, 開発]
  - [開発]
  - [開発]
  - [開発]
  - [AI, 開発]
  - [開発]
  - [開発]
  - [開発]
  - [AI, 社会]
---

Anthropic と OpenAI が、自社の未公開モデルが見つけた暗号の弱点について共同声明。Mistral はエージェント「Vibe」を出し、Google は Android のチェックアウトを8秒未満に縮めた ABFS を OSS 化した。足元の安全と開発の速さ、両方が動いた週末。

1. [Anthropic と OpenAI、AI が見つけた暗号の弱点で共同声明](https://www.anthropic.com/news/joint-statement-cryptography) (HN・英語)<br>
   続報（12/5掲載）。両社が別々に見つけて米政府に報告済みで、NIST の耐量子標準は影響外と明言

2. [Mistral、Le Chat を改め巨大コード向けエージェント「Vibe」に](https://mistral.ai/products/vibe/) (HN・英語)<br>
   仏 AI 企業 Mistral のチャット兼エージェントで、長時間かかる作業をまるごと任せる使い方を想定

3. [Google、Android のビルドを速めた「ABFS」を OSS 化](https://www.infoq.com/news/2026/12/google-abfs-large-git-repos/) (InfoQ・英語)<br>
   チェックアウトが約36分から8秒未満に。ビルドが触るファイルだけを仮想ファイルシステムで取り寄せる

4. [CircleCI、テストに割くマシン数を自動で増減する機能](https://www.infoq.com/news/2026/12/circleci-ai-testing/) (InfoQ・英語)<br>
   パイプライン時間の最大半分を占めるテストを、実行するテストの選別とあわせて削る狙い

5. [トーバルズ氏、Linux 7.4-rc5 に出た4万行の PR に激怒](https://japan.zdnet.com/article/35255699/) (はてブ)<br>
   94コミット・68ファイルに及ぶ変更で、AI によるバグ混入にも触れつつ最終的には取り込みを承諾

6. [推論エンジン「SGLang」1.0、167GB の MoE を16GB GPU 1枚で](https://qiita.com/nakanokensetsu/items/9b705b8f254deffdae7f) (Qiita)<br>
   RTX 5070 Ti と RAM 62GB で約14 tok/s。ただし公開構成は同時1本で、本番の置き換えには向かない

7. [Cloudflare、リーダー不在でも進む合意アルゴリズム「QuePaxa」を採用](https://www.infoq.com/news/2026/12/quepaxa-consensus-algorithm/) (InfoQ・英語)<br>
   各地に散った基盤をまとめる実験的サービス「Meerkat」で使い、Raft のような定番をあえて外した

8. [UIRequiresFullScreen を外したら App Store Connect でエラー 90474](https://qiita.com/ogutaro/items/9dbadbdade27d0bd4041) (Qiita)<br>
   iPad のウィンドウリサイズ対応で起きた例。原因はビルド設定の向き指定が Info.plist に入っていなかったこと

9. [TimeTree が和暦表示で踏んだ不具合と、日付処理の注意点](https://zenn.dev/timetree/articles/833d203a1abc92) (Zenn)<br>
   端末の暦設定で書式を切り替える iOS アプリの例。西暦用テンプレートのままだと元号が消え「8年12月」に

10. [5.4億円の政府チャットボット、安野氏が AI で1時間で作り直す](https://news.tv-asahi.co.jp/news_politics/articles/900205974.html) (はてブ)<br>
   チームみらい党首が FAQ 方式の「Govbot」に代わるものをライブ配信で組み、費用の大きさを問題視
