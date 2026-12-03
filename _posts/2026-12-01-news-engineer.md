---
layout: post
title: "Anthropic の格子暗号攻撃、研究者団体が初期評価（ソフトウェアエンジニア）"
date: 2026-12-01
profile: engineer
tags: [AI, 開発, セキュリティ, ビジネス, ハードウェア]
serendipity: [10]
article_tags:
  - [AI, セキュリティ]
  - [AI]
  - [開発, ビジネス]
  - [AI, 開発]
  - [AI, 開発]
  - [AI, 開発]
  - [開発, ハードウェア]
  - [開発]
  - [開発]
  - [AI, ビジネス]
---

Anthropic が見つけた格子暗号への量子攻撃を、暗号研究者の CIRG が初期評価。同社は次期モデルの事前学習も1月へずらした。開発ツールでは Cursor が Grok Build に名前を変え、エージェントを「チケットで回す」道具も出てきた。

1. [Anthropic の格子暗号への攻撃、暗号研究者グループ CIRG が初期評価](https://cirg.org/statements/1/) (HN・英語)<br>
   量子攻撃の対象は NIST 標準の土台の module 格子で、古典計算での改善は無いと整理

2. [Anthropic、次期モデルの事前学習を少なくとも6週間延期](https://techcrunch.com/2026/11/30/anthropic-delays-its-next-ai-model-as-amodei-calls-for-laws-to-slow-the-frontier/) (TechCrunch・英語)<br>
   アモデイ CEO によれば、RL や推論の技術者100人超を安全対策の仕事へ移す

3. [Cursor が「Grok Build」に改名、SpaceX 傘下で統合](https://grok.com/news/cursor-is-now-grok-build) (はてブ・英語)<br>
   IDE はデスクトップ版として続き、端末用の TUI に Cursor のエージェント基盤が入る

4. [コーディングエージェントをチケットで回す「Symphony」](https://symphony.stavros.io) (HN・英語)<br>
   OpenCode などを bubblewrap の砂場で動かし、SSH 鍵や他のチケットからは隔離する自前ホスト型

5. [DoorDash、検索と推論を切り離して LLM の検索費を98%削減](https://www.infoq.com/news/2026/11/doordash-decoupled-search/) (InfoQ・英語)<br>
   MCP 互換のゲートウェイで検索業者を差し替え可能にし、結果のキャッシュも共有する設計

6. [t-wada 氏、SmartHR で「ソフトウェア開発のいまとこれから」を講演](https://tech.smarthr.jp/entry/2026/11/30/132234) (はてブ)<br>
   社内調査で見えた「増えたコード量に人の検証が追いつかない」不安を起点に、テストとレビューの今後を語った

7. [NVIDIA GPU 用の Linux カーネルドライバを Rust でクリーンルーム実装「nvdriver」](https://github.com/QuixiAI/nvdriver) (HN・英語)<br>
   純正の CUDA や PyTorch をそのまま動かしつつ、P2P などの制限を外すと作者は主張

8. [iPhone Duo の内側画面でカメラ映像が90度回る原因と直し方](https://zenn.dev/genda_jp/articles/0a5edde8099f98) (Zenn)<br>
   画面の向きから videoOrientation を決める従来の実装が崩れる理由を iOS 27.2.1 で検証

9. [WebKit を使った約14MBの Mac 用ブラウザ「Search」](https://github.com/driceroland/Search) (GitHub Trending・英語)<br>
   デザイン事務所 Office Commun 製で、ツールバーも開始ページも持たず入力欄が一つだけ

10. [衛星画像と AI で橋や建物の崩落を予測する Caelus Space](https://techcrunch.com/2026/11/30/this-startup-uses-ai-to-predict-building-and-bridge-collapses-from-space/) (TechCrunch・英語)<br>
   元イスラエル軍の画像分析官2人が創業し、2mm 精度の地盤変動から予兆を拾うとして300万ドル調達
