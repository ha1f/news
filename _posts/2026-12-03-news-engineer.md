---
layout: post
title: "NSA が耐量子暗号へ即時移行を勧告、エージェント前提の言語も（ソフトウェアエンジニア）"
date: 2026-12-03
profile: engineer
tags: [AI, 開発, セキュリティ]
serendipity: [10]
follow_ups: {1: 1}
article_tags:
  - [セキュリティ]
  - [AI, 開発]
  - [開発]
  - [AI, 開発]
  - [開発]
  - [開発]
  - [開発]
  - [AI, 開発]
  - [AI]
  - []
---

NSA が耐量子暗号への「即時移行」を勧告し、P-256 や X25519 の安全性に疑問符。一方で、コードを書くのは人ではなくエージェントだという前提の言語やフレームワークが相次いで登場。形式検証と型で AI の出力を縛る流れが、今日の記事を貫く一本の線です。

1. [NSA の耐量子暗号「即時移行」勧告をどう読むか](https://words.filippo.io/nsa-advisory/) (HN・英語)<br>
   続報（12/1掲載）。暗号技術者 Filippo Valsorda 氏が、256ビット楕円曲線は弱い恐れがあり RSA と P-384 はつなぎ、移行先は ML-KEM と ML-DSA と読み解く

2. [エージェントが書く前提の言語「Truss」](https://github.com/finiteloop/truss) (HN・英語)<br>
   書きやすさより人による検証のしやすさを優先し、トークンを使ってでも正しさを形式検証する設計方針を示した

3. [Laravel に Rust 版、PHP 版の18倍のスループット](https://forest.watch.impress.co.jp/docs/news/2161046.html) (はてブ)<br>
   列名やクエリの型をコンパイル時に検査し、新規アプリには書き方を教えるエージェントスキルが最初から入る

4. [AI に機械語を直接最適化させ、-O3 超えを Lean 4 で証明](https://zenn.dev/koukyosyumei/articles/c12422d128b9c6) (Zenn)<br>
   コロンビア大の研究者が、自作ツール NoCompiler に2つの機械語の機能等価性を検証する機能を足して試した

5. [TLA+ のモデル検査を GPU で TLC の4600倍速く「Warpspec」](https://praveenperera.com/blog/tla-model-checking-4600x-faster-on-a-gpu/) (HN・英語)<br>
   仕様を Rust の状態機械に変換し、PaxosCommit の検査が TLC の4時間40分から RTX 5090 で3.65秒に

6. [Swift 用ミューテーションテストツール「xcmutate」を公開](https://zenn.dev/zaico/articles/b806aaf55ec03c) (Zenn)<br>
   コードを全部 AI に書かせる方針の ZAICO で、テストの質を確かめるために作った MIT ライセンスのツール

7. [iOS アプリを作るなら CloudKit は外せない](https://kouki.hatenadiary.com/entry/2026/12/03/001136) (はてブ)<br>
   個人開発者が SwiftData との組み合わせ方や公開データベースの使いどころを、自作アプリの実例で紹介

8. [Cloudflare、エージェント用ブラウザエンジン「Kitesurf」を OSS 化](https://www.infoq.com/news/2026/12/cloudflare-kitesurf-open-source/) (InfoQ・英語)<br>
   Rust と Wasm 製で Chrome DevTools Protocol を話し、Apache 2.0 で公開。予告から3カ月遅れでの公開

9. [AWS、Anthropic の Claude を初めてオンプレミスで提供](https://techcrunch.com/2026/12/02/aws-is-making-anthropic-claude-available-on-premises-for-the-first-time/) (TechCrunch・英語)<br>
   顧客のデータセンターで動く AWS の AI Factories 経由で、自社基盤上でエージェントを動かす新サービスも併せて発表

10. [漢字を部首と部品から覚える無料サービス「Kanly」](https://p.migdal.pl/kanly/) (HN・英語)<br>
   常用漢字2136字を部品の組み合わせと間隔反復で学び、レベル判定で既に知る字は飛ばす作り
