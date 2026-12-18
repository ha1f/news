---
layout: post
title: "Mistral が小型オープンモデル、OpenCode は Electron から Rust へ（ソフトウェアエンジニア）"
date: 2026-12-18
profile: engineer
tags: [AI, 開発, ハードウェア]
serendipity: [10]
shared_with_main: {1: 2, 5: 1}
article_tags:
  - [AI]
  - [開発]
  - [開発]
  - [開発, AI]
  - [AI, 開発]
  - [AI, 開発]
  - [AI, 開発]
  - [開発]
  - [開発]
  - [ハードウェア]
---

Mistral が NVIDIA と組んだ小型のオープンモデル「Mistral 5」を公開し、OpenCode はデスクトップ版から Electron を外した。Go 1.28 の RC も出て、言語とツールの足回りが一斉に軽くなる朝。国内ではデジタル庁が AI 駆動開発の指針を出し、エージェントに任せる開発の「型」づくりが官民で進む。

1. [Mistral、NVIDIA と共同開発の小型オープンモデル「Mistral 5」](https://techcrunch.com/2026/12/17/mistral-takes-aim-at-chinas-open-ai-dominance-with-two-new-models/) (TechCrunch・英語)<br>
   Nano は総パラメータ95B・稼働7Bの MoE で、中国勢のオープンモデルと性能と効率を競う

2. [OpenCode、デスクトップ版を Electron から Rust 製の Rune に移行](https://opencode.ai/changelog/v2.6.0) (HN・英語)<br>
   AI コーディングツール OpenCode の v2.6.0 で、インストーラは最大4割小さくなり、同じアプリがブラウザでも動く

3. [Go 1.28 の RC 公開、複合リテラルの型を省略可能に](https://go.dev/doc/go1.28) (HN・英語)<br>
   ビルドは約2割速く、オブジェクトファイルも約2割縮小。可搬な SIMD API も入り、正式版は2027年2月予定

4. [コーディングエージェントの Rust 移植を検証する「Rust Anything」](https://www.infoq.com/news/2026/12/automated-rust-transcoding/) (InfoQ・英語)<br>
   既存アプリの挙動を録画して再生し、全ケースが一致するまでデプロイを止める MCP サーバー。FFI 越しの単発呼び出しは遅くなる

5. [デジタル庁、政府システム向けの「AI駆動開発実践ガイドブック」を公表](https://www.digital.go.jp/press/f6c7d91a-85ac-48ce-b5d8-c6dbb2495c79) (はてブ)<br>
   工程別のプロンプト例22件、権限やサンドボックスの設定例、5種類のチェックリストまで収録

6. [Anthropic、Claude Code のベストプラクティスを「プロンプトから環境設定へ」と刷新](https://claude.dev/blog/rethinking-claude-code-best-practices/) (はてブ・英語)<br>
   何時間も走る長いセッションを安全に保ち、自前の検証を通るコードで終えるための設定を、Lydia Hallie 氏が解説

7. [Lovable、ネイティブの iOS・Android アプリもバイブコーディングで作成可能に](https://techcrunch.com/2026/12/17/lovable-now-lets-you-vibe-code-native-ios-and-android-apps/) (TechCrunch・英語)<br>
   ノーコード AI ビルダーの Lovable が全プランで対応し、ストア申請まで担う。先行する Replit と競合に

8. [Apple シリコンの Mac で、外部モニターの輝度を Swift から変える](https://zenn.dev/moun/articles/dca4dbeba23a0e) (Zenn)<br>
   輝度を自動で切り替える Mac アプリの作者が、よくある DDC/CI のサンプルでは足りなかった5点を整理

9. [Mac 全体で Cursor 風の Tab 補完、入力ソースの仕組みで描画する設計](https://zenn.dev/xinyao27/articles/960432ccbc1600) (Zenn)<br>
   浮きウィンドウ方式がズレる理由と、ターミナルやパスワード欄で補完を出さない安全策までを解説

10. [Backblaze の HDD 故障率、2026年7〜9月期の最多は Seagate の12TB](https://gigazine.net/news/20261217-backblaze-drive-stats-q3-2026/) (GIGAZINE)<br>
   約37万台を集計し、年間故障率8.59%の ST12000NM0007 が最多。ただし運用は962台と少数
