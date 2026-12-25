---
layout: post
title: "定期実行ツール anacron に裏口、360万行を0.2秒で調べる新言語（ソフトウェアエンジニア）"
date: 2026-12-25
profile: engineer
tags: [AI, 開発, セキュリティ, 科学, デザイン]
serendipity: [11]
follow_ups: {3: 2}
article_tags:
  - [セキュリティ]
  - [開発]
  - [セキュリティ]
  - [開発, AI]
  - [開発, AI]
  - [開発, AI]
  - [開発]
  - [AI, 開発]
  - [開発]
  - [デザイン]
  - [科学]
---

Google のセキュリティ担当者が、定期実行ツール anacron に約1年前から潜んでいたバックドアを報告した。iPhone では、AirDrop で届いた PDF から操作なしで端末を乗っ取る実演も。開発の現場からは、360万行を約0.2秒でチェックする新言語や、テスト時間を7割削った設定の記録が届いている。

1. [Google、定期実行ツール「anacron」に潜むバックドアを発見](https://www.openwall.com/lists/oss-security/2026/12/24/12) (HN・英語)<br>
   対象は 2.3-46〜2.3-53。ハッシュが一致する4KBのファイルを root で実行する仕掛けで、手元での再現手順も載る

2. [360万行の変更チェックが約0.2秒、新言語「Blood」](https://gigazine.net/news/20261224-blood-language/) (GIGAZINE)<br>
   GC なしの所有権方式ながらライフタイムの記述は不要で、結果が変わらないテストは実行を省ける

3. [AirDrop で PDF を送るだけで iPhone を乗っ取る攻撃、Calif が実演](https://calif.io/research/airdrop) (HN・英語)<br>
   続報（メイン 12/22掲載）。iOS 27.3.1 で直った TLS の欠陥が起点で、受信を「連絡先のみ」にしていても iOS 27.3 では防げない

4. [Claude Code の auto mode、2月16日から古い版では使えなくなる恐れ](https://claude.com/changelog/auto-mode-changes-february-16) (Anthropic・英語)<br>
   安全確認がサーバー側に一本化されるため、CLI は 2.1.345 以降が必要で、CI や自前ランナーも更新の対象

5. [カミナシ、AI エージェントも使う前提で運用 CLI を設計](https://kaminashi-developer.hatenablog.jp/entry/2026/12/25/cli-design-for-ai-agents) (はてブ)<br>
   エラー出力などの工夫は人にも効いた一方、取り消せない操作の確認だけは人と AI で扱いを分けた

6. [InfoQ、2026年のアーキテクチャ動向レポートを公開](https://www.infoq.com/articles/architecture-trends-2026/) (InfoQ・英語)<br>
   単純な RAG がコンテキスト設計を経て「ハーネスエンジニアリング」へ移る流れと、AI・量子計算が生む脅威を整理

7. [Vitest の設定を見直し、テストが120秒から33秒に](https://zenn.dev/socialplus/articles/a06277d632f76d) (Zenn)<br>
   Social PLUS の実測では、版を5に上げただけだと1秒しか縮まず、効いたのは vmForks と happy-dom への変更

8. [Mac で95B の MoE を約23GiB で動かす Rust 製エンジン「Inferrax」](https://github.com/erfanzar/inferrex) (HN・英語)<br>
   MLX や llama.cpp に頼らず Metal 4.1 で一から実装し、Claude Code の接続先をローカルに向けられる

9. [「はな」は花か鼻か、Apple のトークナイザーで日本語の単語を引く](https://zenn.dev/tudoran/articles/e06d16e20c7bca) (Zenn)<br>
   日本語学習アプリの開発者の測定で、調整用の文章は正答率が5.6ポイント伸びても、初見の文章では0.2ポイント止まり

10. [Photoshop の代わりを目指す Mac 用の無料画像編集アプリ「Compositor」](https://github.com/robbietilton/Compositor) (GitHub Trending・英語)<br>
   Xcode プロジェクトごと公開され機能を自由に改造でき、MCP を有効にすれば Claude などからも操作できる

11. [「感染するがん」を魚で初めて確認、ナマズからナマズへ移る](https://gigazine.net/news/20261225-catfish-transmissible-cancer/) (GIGAZINE)<br>
   米国とカナダにまたがる湖で、2014〜2017年の調査では成魚の約3割に黒いこぶがあり、正体は皮膚がんだった
