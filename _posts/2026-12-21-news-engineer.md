---
layout: post
title: "TypeScript 7.1 が tsc に公式プラグイン、SQL も型付きで import（ソフトウェアエンジニア）"
date: 2026-12-21
profile: engineer
tags: [AI, 開発, セキュリティ, ハードウェア, 社会]
serendipity: [10]
article_tags:
  - [開発]
  - [開発]
  - [開発]
  - [セキュリティ, 開発]
  - [セキュリティ]
  - [AI, 開発]
  - [AI, ハードウェア]
  - [AI, 開発]
  - []
  - [社会]
---

TypeScript 7.1 が tsc に公式のプラグイン機構を入れ、SQL や TOML のファイルまで型の世界に取り込む。Gemini ではアカウントなしで他人のチャットのタイトルが届く穴が報告され、トークンの盗用に備える DPoP の解説も多く読まれた。道具の側では Claude API の Rust SDK や、7ドルのマイコンで iPhone を AI に操らせる試みも。

1. [TypeScript 7.1、tsc に公式プラグイン「Content Mappers」](https://colinhacks.com/essays/typescript-content-mappers) (HN・英語)<br>
   .sql や .toml、Vue のファイルを .ts から import して型が付き、LSP の小細工が要らなくなる

2. [「State of JavaScript 2026」公開、フレームワーク選びの意味は薄れたか](https://www.publickey1.jp/blog/26/state_of_java_script_2026ai.html) (Publickey)<br>
   世界の技術者約2600人の回答を、AI がコードを書く時代の流れと重ねて Publickey が読み解く

3. [Z3・Quint・Alloy・Lean 4 など、仕様検証の形式言語17種を比較](https://zenn.dev/neko3cs/articles/formal-spec-verification-tools-comparison) (はてブ)<br>
   DSL を仕様の正本にする流れを追ってきた筆者が、検証ツールを横並びで試した続編

4. [Authorization: Bearer をやめて DPoP を使おう](https://zenn.dev/indigo_san/articles/dpop-instead-of-bearer) (Zenn)<br>
   盗まれるとそのまま使われる Bearer の弱点を、ブラウザやモバイルなど公開クライアントの立場から説く

5. [Gemini の更新配信から、他人のチャットのタイトルが丸見えに](https://paul.koeck.dev/writeups/gemini-chat-titles) (HN・英語)<br>
   Google の配信サービス Punctual の購読がパスの前方一致で、アカウントなしでも他人の更新が届いたと研究者が報告

6. [Anthropic、Claude API の Rust SDK をパブリックベータで公開](https://claude.com/changelog/rust-sdk-for-claude-api) (Anthropic・英語)<br>
   cargo add anthropic で入り、Bedrock や Google Cloud 経由でも動く。1.0 まではマイナー版でも破壊的変更がありうる

7. [7ドルの ESP32 で AI に実機の iPhone を操作させる「esp32-iphone-agent」](https://github.com/onehumanbeing/esp32-iphone-agent) (GitHub Trending・英語)<br>
   画面は AirPlay で受けて操作は USB HID で送る構成で、Mac も開発者アカウントも脱獄も要らない

8. [xctrace のトレースを AI に6回読ませたら、重い処理の上位3つがぶれた](https://zenn.dev/mochiai/articles/xctrace-ai-six-runs) (Zenn)<br>
   Instruments の Time Profiler の結果で、共通して挙がる関数の件数は6回とも一致したと確かめた

9. [アプリごとに音量を変えられる macOS のメニューバーアプリ「FineTune」](https://github.com/ronitsingh10/FineTune) (GitHub Trending・英語)<br>
   有料の SoundSource に代わる無料のオープンソースで、出力先の振り分けや10バンド EQ にも対応

10. [デスクワークの人にすすめたい趣味は、乗馬](https://blog.nishimu.land/entry/2026/12/20/180002) (はてブ)<br>
   筆者が、体幹が鍛えられて腰痛が治り、乗っている間はスマホから離れられると実感を語る
