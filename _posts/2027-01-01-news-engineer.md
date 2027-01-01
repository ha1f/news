---
layout: post
title: "ChatGPT デスクトップ版にコード送信の報告、Nim 後継に初の安定版（ソフトウェアエンジニア）"
date: 2027-01-01
profile: engineer
tags: [AI, 開発, セキュリティ, 科学]
serendipity: [11]
article_tags:
  - [AI, セキュリティ]
  - [開発]
  - [開発]
  - [AI, 開発]
  - [AI, 開発]
  - [開発]
  - [開発]
  - [開発, AI]
  - [開発]
  - [開発]
  - [科学]
---

ChatGPT のデスクトップアプリに「hi」と送っただけで、未コミットのコードが OpenAI に渡る。通信を解析したセキュリティ企業 Mooth が、学習も分析もオフにした状態で再現したと報告した。言語では Nim の後継 Nimony が初の安定版に到達し、PayPal や将棋 AI の現場からは、AI に開発を任せた具体的な記録が届いた。

1. [ChatGPT デスクトップ版、学習も分析も切った状態でコードを送信か](https://mooth.ai/blog/chatgpt-desktop-privacy-switch-bypass) (HN・英語)<br>
   Mooth の検証では、Git の未コミット差分が1回で最大1MiB、平文で送られた。単体の Codex CLI は対象外

2. [Nim の後継言語「Nimony」、初の安定版 6.0.0 を公開](https://nimony.org/version_6_0_0.html) (HN・英語)<br>
   添字の範囲をコンパイル時に証明して実行時の検査を省き、C コンパイラなしで機械語を出す

3. [SwiftUI 風のコード1つで iOS と Android を作る「Swift Native」](https://zenn.dev/rakko_builds/articles/7b83dbef2ee257) (Zenn)<br>
   まだ試作段階の OSS で、描画は React Native の Fabric が担当。保存後の反映は2〜10秒が目安

4. [PayPal、18カ月の見積もりだった画面刷新を AI 群で1週間で試作](https://www.infoq.com/news/2026/12/paypal-multi-agent-workflow/) (InfoQ・英語)<br>
   新旧の画面を2体のブラウザ操作 AI に同時に触らせて比較し、作業時間の6〜7割を検証に充てた

5. [将棋 AI「やねうら王」の作者、GPT-6.3 に学習器の高速化を一晩任せる](https://yaneuraou.yaneu.com/2026/12/31/astra-6-3-is-breaking-shogi-ai/) (はてブ)<br>
   朝には先行する学習器 tatara と同程度の速さに。上位の開発者には実験の計画から分析まで任せる人も

6. [四半期5回の手動性能テストを、200回超の自動実行に変えた手順](https://www.infoq.com/articles/performance-testing-platform-self-service/) (InfoQ・英語)<br>
   日に200万人以上が使うメッセージ基盤の担当チームが、まず環境の安定に投資した理由を説明

7. [AWS の Lambda MicroVMs、初回の自動再開は12台すべてでエラー](https://qiita.com/Haradasn/items/890fbdfaca196db9a73c) (Qiita)<br>
   メモリを残して止められる VM を東京で実測。2回目以降は約0.58秒で返るが、呼ぶ側に再試行が要る

8. [「ソファに猫2匹、犬なし」で写真を探すコマンド「picgrep」](https://github.com/sunmodza/picgrep) (HN・英語)<br>
   物体の数や位置、画像内の文字を条件にでき、処理は手元の PC で完結。CI や AI エージェントにも対応

9. [DHH の Linux「Omarchy」を Mac で試せるアプリ「Try Omarchy」](https://github.com/omacom/try-omarchy) (GitHub Trending・英語)<br>
   仮想マシンから Touch ID や Mac のカメラも使える。Apple シリコンと約15GB の空きが必要

10. [Mac 同士を直結する画面共有、「Strict」の開発元が設計を解説](https://strict.ai/blog/peer-to-peer-mac-screen-sharing) (HN・英語)<br>
    Tailscale の上で映像と操作の通信を分け、入力の遅れを防ぐ。Apple 標準機能で足りる場面も明記

11. [薬はなぜ苦いのか、苦味を消しきれない事情を専門家が解説](https://gigazine.net/news/20270101-why-medicine-bitter/) (GIGAZINE)<br>
    薬の約3分の2は苦味の受容体を刺激する構造を持ち、完全に取り除こうとすると効き目が落ちる
