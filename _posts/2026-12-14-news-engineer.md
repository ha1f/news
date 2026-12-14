---
layout: post
title: "AI エージェントがモニター303機種から HDCP の鍵を抽出（ソフトウェアエンジニア）"
date: 2026-12-14
profile: engineer
tags: [AI, 開発, セキュリティ, 科学]
serendipity: [10]
article_tags:
  - [セキュリティ, AI]
  - [セキュリティ]
  - [開発, AI]
  - [AI, 開発]
  - [開発]
  - [開発]
  - [開発]
  - [開発, AI]
  - [開発]
  - [科学]
---

モニター303機種のファームウェアから、AI エージェントが HDCP 2.x の秘密鍵を12個掘り当てた。国内ではウォンテッドリーが不正アクセスで全サービスを停止。エージェントの文脈節約ツールから端末内 LLM、Go の新コンパイラまで、手を動かす人向けの話題が並ぶ週明け。

1. [AI エージェント、303機種のモニターから HDCP 2.x の鍵を抽出](https://mlq.ai/news/ai-agent-cracks-hdcp-2x-hdmi-encryption-using-private-keys-from-303-monitor-models/) (HN・英語)<br>
   Vector 35 の研究者が公開ファームウェア814件を解析させ、得た鍵で 4K 配信の復号まで確かめた

2. [ウォンテッドリー、不正アクセスで Wantedly の全サービスを停止](https://www.itmedia.co.jp/news/article/2612/14/2000003985/) (はてブ)<br>
   13日午前に侵入を確認して午後に停止、名刺管理や転職 AI「Mendy」も止まり再開時期は未定

3. [コーディングエージェントの文脈を節約するプラグイン「context-mode」](https://github.com/mksglu/context-mode) (GitHub Trending・英語)<br>
   ツール出力をサンドボックスに逃がし SQLite の全文検索で引く方式で、Claude Code や Codex など10種超に対応

4. [Grafana Labs、監視に特化したオープンウェイトモデル「O11y-1 Flash」](https://www.publickey1.jp/blog/26/grafana_labsaiai.html) (Publickey)<br>
   Qwen3.8-27B を社内のエージェント対話約1.2万件で調整し、MCP 経由でダッシュボード作成や障害調査を担う

5. [GTA VI の配信で、AWS の CloudFront が平時の4.1倍に](https://www.infoq.com/news/2026/12/cloudfront-gta-vi-launch/) (InfoQ・英語)<br>
   200GB 超のゲーム配信でピークは毎秒122テラビット、エッジのキャッシュヒット率は98.4%だった

6. [Android CLI の隠し機能「apksim」、エミュレータなしで UI テスト](https://zenn.dev/syarihu/articles/bbfb782fef0ebc) (Zenn)<br>
   約1.6秒・0.5GB で起動し、AGP 9.5.3 なら connectedAndroidTest も通るが 8 系では動かなかった

7. [Swift 6 で CLLocationManager を持つクラスを Sendable にする](https://zenn.dev/wakwak_y/articles/a1b22d05e06cbc) (Zenn)<br>
   @MainActor での隔離から始め、メインスレッド外で扱うと起きる問題と対処を順にたどる

8. [端末内 LLM の Foundation Models で、日本語の質問をアプリの操作に](https://zenn.dev/pokekatracker/articles/1ceb174dbc1f33) (Zenn)<br>
   個人開発のポケモンカード管理アプリが、「今週下がったのは？」のような入力を答えの画面へつなぐ仕組み

9. [MLIR と LLVM で作った Go コンパイラ「marmot」](https://marmot.gaurav.zip/) (はてブ・英語)<br>
   Go の標準ライブラリをそのまま使い、go build より小さく速いバイナリを出す実験段階の処理系

10. [古代 DNA で見ると、現代の犬種の系統は中世まで現れない](https://arstechnica.com/science/2026/12/europes-dog-breeds-can-be-traced-back-to-the-middle-ages/) (HN・英語)<br>
   バルセロナの研究チームの Nature 論文で、ダックスフントは正式な犬種化より数世紀前に分かれていた
