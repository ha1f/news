---
layout: post
title: "JetBrains が後継 IDE を発表、Bun 1.5 は JavaScript を機械語に（ソフトウェアエンジニア）"
date: 2026-12-22
profile: engineer
tags: [AI, 開発, セキュリティ]
serendipity: [11]
shared_with_main: {1: 1}
article_tags:
  - [AI]
  - [開発]
  - [セキュリティ, AI]
  - [AI, 開発]
  - [AI, 開発]
  - [開発]
  - [AI, 開発]
  - [開発, セキュリティ]
  - [開発]
  - [開発]
  - []
---

Anthropic が Claude Opus 5.6 と Sonnet 5.6 を、価格を据え置いて公開した。JetBrains は言語別に分かれていた IDE を1つにまとめる後継製品を発表し、Bun は JavaScript を機械語にする段階へ。一方、エージェント用スキルの配布サイトでは、人気上位に並んだ偽スキルが Windows の情報を盗んでいた。

1. [Anthropic、「Claude Opus 5.6」と「Sonnet 5.6」を公開](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6) (HN・英語)<br>
   両モデルとも価格は 5.5 と同じ。Opus は図表の読み取りや3D制作が伸び、Sonnet は無料プランの既定に

2. [JetBrains、全言語対応の後継 IDE「JetBrains Focus」を発表](https://www.publickey1.jp/blog/26/jetbrainsidejetbrains_focusai.html) (Publickey)<br>
   基本機能は無料で、デバッガーなどはプラグインで足す形。早期アクセスは2027年初頭に始まる

3. [skills.sh に偽スキル約9100件、人気上位から Windows の情報を窃取](https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/) (HN・英語)<br>
   JFrog の調査。導入数を水増しして上位に押し上げ、エージェントにスクリプトを実行させる手口で、攻撃は今も続く

4. [Pi の開発元 Earendil、複数人で AI エージェントを作り動かす「Pi Roam」](https://techcrunch.com/2026/12/21/earendil-releases-pi-roam-an-open-source-agentic-operating-system/) (TechCrunch・英語)<br>
   Pi は OpenClaw の土台にもなったオープンソースのハーネス。その拡張性を端末の外へ広げ、共同作業に対応

5. [Rust 製のコーディングエージェント「jcode」、並列実行のメモリを節約](https://github.com/1jehuang/jcode) (GitHub Trending・英語)<br>
   常駐プロセスを共有する設計で、作者の計測では画面なしの10セッションが合計約62MiBに収まる

6. [Bun 1.5、JavaScript/TypeScript を機械語にする AOT コンパイラを搭載](https://www.publickey1.jp/blog/26/bun_15javascripttypescriptaot.html) (Publickey)<br>
   起動は JIT 比で最大4.7倍速く、Claude Code に使うとメモリと CPU の消費が40%減ったという

7. [CyberAgent、仕様を知る人がいない10年超の SNS アプリを AI で作り直す](https://developers.cyberagent.co.jp/blog/archives/68521/) (はてブ)<br>
   仕様書を起こす方式は正誤を誰も判断できず断念。旧システムの実際の動きを正解に据えた5人の1年

8. [Pinterest、不正検知基盤「Guardian」を3つの実行経路に分けて再構築](https://www.infoq.com/news/2026/12/pinterest-guardian-v2-abuse/) (InfoQ・英語)<br>
   分析・常時処理・過去データの再生を独立させ、索引の対象を実質2万列から1000列まで絞った設計がわかる

9. [SwiftPM のテストターゲットを100個から1個に束ね、実行が260秒から14秒に](https://zenn.dev/d_date/articles/swiftpm-test-bundle-merge) (Zenn)<br>
   500件のテストで比較し、10個に束ねた時点で効果の約9割が出た。依存の境界が緩むという代償も整理

10. [iOS 27 の新 API で、VoiceOver の読み上げ確認はどこまで自動化できるか](https://qiita.com/a-matsu/items/fa26bbb7f84bddf6e09a) (Qiita)<br>
    NTTテクノクロスの松本氏が検証。要素ごとの内容は UI テストで確かめられるが、日本語の読み方は手動が残る

11. [「Myst」の生みの親ランド・ミラー氏が引退へ](https://www.4gamer.net/games/999/G999905/20261221017/) (はてブ)<br>
    共同創設した Cyan Worlds を2027年1月1日付で離れ、会社は新体制で次の作品の開発を続ける
