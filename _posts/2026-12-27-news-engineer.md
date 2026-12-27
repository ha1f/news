---
layout: post
title: "ノート PC の AI が最先端に11カ月差、横断パッケージ管理「nami」登場（ソフトウェアエンジニア）"
date: 2026-12-27
profile: engineer
tags: [AI, 開発, 社会]
serendipity: [11]
follow_ups: {8: 3}
article_tags:
  - [AI]
  - [開発]
  - [開発]
  - [開発]
  - [開発, AI]
  - [開発, 社会]
  - [開発]
  - [開発]
  - [開発]
  - [AI, 開発]
  - [社会]
---

48GB の MacBook Pro に載る AI が、最先端モデルに平均11.2カ月で追いつく。Epoch AI がそんな集計を出した。足元の開発環境では、Rust 製のパッケージマネージャー「nami」が登場し、1983年製の端末が systemd の隠れた動きをあぶり出した。年明け1月1日にはカリフォルニア州の年齢確認法も施行され、Mac アプリの対応例が出ている。

1. [ノート PC で動く公開 AI モデル、約11カ月で最先端に追いつく](https://epoch.ai/data-insights/laptop-open-models-eci-gap) (HN・英語)<br>
   調査団体 Epoch AI が400億パラメータ未満のモデルを集計し、上位3つは実機でコーディング作業も試した

2. [1983年製の端末を Debian につないだら、systemd の隠れた動きが見えた](https://gihyo.jp/article/2026/12/daily-linux-261225) (はてブ)<br>
   画面の乱れを追った Debian 開発者が、bash のプロンプト表示に割り込む100行超のスクリプトを見つけた

3. [Linux と Mac のアプリを1つのファイルで管理する「nami」](https://namios.dev/#) (HN・英語)<br>
   Rust 製で Nix 本体は不要。nixpkgs や Homebrew、AUR を横断し、python3@3.12 のような版指定もできる

4. [サイトの通信を記録し、型付き API クライアントを作る「reverse-api-engineer」](https://github.com/kalil0321/reverse-api-engineer) (GitHub Trending・英語)<br>
   ブラウザ操作は人でも AI でもよく、出力は Python や TypeScript、Go など10言語から選べる

5. [Claude Code、自動レビューの見逃しを過去のバグで測る「/eval-builder」](https://claude.com/changelog/eval-builder-for-code-review-beta) (Anthropic・英語)<br>
   後で直した不具合入りの PR をマージ時点の状態で再レビューし、漏れた分は REVIEW.md の規則で補う

6. [カリフォルニア州の年齢確認法が1月施行、Mac アプリでの対応を実機で検証](https://zenn.dev/kyome/articles/cf1105e122d9ee) (Zenn)<br>
   常駐アプリ「RunCat Neo」の作者が、Apple の DeclaredAgeRange で要求済みフラグの保存が要らない理由などを整理

7. [iOS の買い物リストアプリに CloudKit の共有機能、開発者がはまった4つの罠](https://zenn.dev/nog_yo/articles/9af52f0441ec1e) (Zenn)<br>
   Core Data の保存は成功するのに同期だけ止まる、履歴を消すと表示件数が2倍になる、といった症状と対処がわかる

8. [Go 1.28 で実行結果が変わる、標準ライブラリの小さな変更集](https://zenn.dev/mattn/articles/162d0bfd272384) (Zenn)<br>
   続報（12/18掲載）。strconv.Unquote の誤りの修正などを、1.27 と開発版で同じコードを動かして見比べる

9. [「モンスト」の数百台規模の DB、4回に分けて Aurora へ移行](https://zenn.dev/mixi/articles/3f3206091ff47f) (Zenn)<br>
   MIXI がリハーサル後の本番で遭った接続断やデッドロック、id = 0 の採番ずれの原因と設定値を公開

10. [Cloudflare、Rust 製の LLM 推論エンジン「Infire」をオープンソースに](https://www.infoq.com/news/2026/12/cloudflare-infire-rust-inference/) (InfoQ・英語)<br>
   最新構造の LLM は動かないが、Kimi K2.7 Code を H200 の8基構成で走らせた自社計測の結果が読める

11. [29年前に海へ流れたレゴ約500万個、希少な「黒いタコ」が海岸で見つかる](https://gigazine.net/news/20261226-rare-lego-piece/) (GIGAZINE)<br>
   流出品のうち4200個しかなく、探す人の間で「聖杯」と呼ばれる部品を、ガーンジー島の住民が拾った
