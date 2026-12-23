---
layout: post
title: "Mac 用 Linux「Aurora」がベータ公開、Claude の構造化出力は仕様変更（ソフトウェアエンジニア）"
date: 2026-12-23
profile: engineer
tags: [AI, 開発, セキュリティ, 科学]
serendipity: [11]
follow_ups: {2: 1}
article_tags:
  - [開発]
  - [AI, 開発]
  - [開発, セキュリティ]
  - [セキュリティ]
  - [セキュリティ, AI]
  - [AI, 開発]
  - [開発, AI]
  - [開発]
  - [開発]
  - [開発]
  - [科学]
---

M1 から M6 までの Mac に Linux を入れられる「Aurora」が、ベータ版として一般公開された。Claude API では新モデルの構造化出力がスキーマ一致を保証しなくなり、GitHub CLI のログインは数時間で切れるトークンが標準に。便利な道具の「当たり前」が静かに変わった、足元の点検日和。

1. [M1〜M6 の Mac で Linux を動かす「Aurora」、ベータ版を公開](https://aurorasilicon.org/) (HN・英語)<br>
   macOS と共存でき、自前の Vulkan 1.4 ドライバーや Touch ID にも対応。導入には macOS 27.2 以降が必要

2. [Claude の新モデル、構造化出力がスキーマ一致を保証しない仕様に](https://claude.com/changelog/structured-outputs-v2) (Anthropic・英語)<br>
   続報（12/22掲載）。Opus 5.6 と Sonnet 5.6 が対象で、一致しない応答は新しい停止理由で終わるため、移行前にアプリの改修が要る

3. [GitHub CLI 2.108、ログイン時のトークンが期限つき標準に](https://qiita.com/shahin0809/items/1ad4f0eab64de277d988) (Qiita)<br>
   旧版で作った無期限トークンは残るため、入れ直しの手順と、他ツールに渡している場合の注意点を解説

4. [Forgejo の開発組織、貢献者の1人に脆弱性を突かれる](https://social.anoxinon.de/@Codeberg/117831508891479730) (HN・英語)<br>
   Git ホスティングの Codeberg が発表。同じソフトを公開運用する人にも、修正まで Actions を止めるよう勧めている

5. [Dev Containers は AI の隔離にならない、認証情報が筒抜けだった話](https://techracho.bpsinc.jp/sakahara-shintaro/2026_12_22/163344) (はてブ)<br>
   ホストで docker login した資格情報をコンテナ内の AI が読めたと気づき、BPS の開発者が代替ツールを自作

6. [AI コーディングエージェント「Devin」、iPhone と iPad に対応](https://techcrunch.com/2026/12/22/cognition-brings-its-ai-coding-agent-devin-to-iphone-and-ipad/) (TechCrunch・英語)<br>
   開発元は Cognition。処理はクラウドで続き、判断が必要になると通知が届く。Android 版も公開テスト中

7. [13年動かした Rails の「落し物ドットコム」、Codex で Go に全面移行](https://zenn.dev/iototaku/articles/deb065a8ddb58a) (Zenn)<br>
   指示から本番稼働まで約2時間半。平均メモリは2,200 MiB から65 MiB に減り、Fargate の最小構成に収まった

8. [独自の規約を Lua で書ける Swift 用 Linter「regula」](https://zenn.dev/khasegawa/articles/9174c766c597af) (Zenn)<br>
   エージェントが編集するたびに回す待ち時間を減らそうと個人が開発。SwiftLint を選ぶべき場面も明記している

9. [iOS 27 の AsyncImage、認証ヘッダー付きの画像取得を実測](https://zenn.dev/mochiai/articles/asyncimage-ios27-urlrequest-session) (Zenn)<br>
   401 が返ってもステータスコードは取り出せず、通信失敗時の挙動は独自の URLSession を渡すかどうかで変わる

10. [Rust 製の UI フレームワーク「Rune」、デスクトップもモバイルも Web も](https://github.com/anomalyco/rune) (GitHub Trending・英語)<br>
    画面なしでも起動でき、AI エージェントが PNG 出力や要素ツリーで自分の作った UI を点検できる。まだ正式版前

11. [親が子どもに「一口だけ」お酒を許すと、数年後の無断飲酒が増える](https://gigazine.net/news/20261222-letting-children-sip-alcohol-backfire/) (GIGAZINE)<br>
    米ニューヨーク州の342人を17歳まで毎年追った調査で、13歳未満の味見がお酒への期待を強める傾向も見えた
