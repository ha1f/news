---
layout: post
title: "楕円曲線への疑いが手元の ssh に、Uber は100万行を自動削除（ソフトウェアエンジニア）"
date: 2026-12-05
profile: engineer
tags: [AI, 開発, セキュリティ, 科学]
serendipity: [11]
follow_ups: {1: 1, 2: 1}
article_tags:
  - [AI, セキュリティ]
  - [セキュリティ]
  - [AI, 開発]
  - [AI, 開発]
  - [開発]
  - [開発]
  - [開発]
  - [開発]
  - [開発]
  - [セキュリティ]
  - [科学]
---

NSA の勧告から3日、256ビット楕円曲線への疑いはエンジニアの手元に降りてきた。Mac の ssh 設定を確かめる記事が出る一方、Uber は AI エージェントで100万行の死んだコードを片付けた。SwiftUI の大量の非推奨対応も AI 任せに。運用と移行の話題が並ぶ一日。

1. [AI は NSA が2015年から知っていた楕円曲線への攻撃を再発見したのか](https://an.dywa.ng/ecc.html) (HN・英語)<br>
   続報（12/3掲載）。今回の発見は月曜の格子暗号への攻撃とは別物で RSA には及ばない、と整理したうえで再発見説を検証する

2. [macOS 標準の ssh、耐量子の鍵交換が優先されていない](https://hnw.hatenablog.com/entry/2026/12/04/214758) (はてブ)<br>
   続報（12/3掲載）。OpenSSH 10.0 は ML-KEM ハイブリッドが既定なのに、筆者の Mac では ecdh-sha2-nistp256 が選ばれていた

3. [Uber の AutoClean、古いフラグ1.6万個と100万行のコードを削除](https://www.infoq.com/news/2026/12/uber-autoclean-flag-cleanup/) (InfoQ・英語)<br>
   AI エージェントの変更を構造変換ツール PolyglotPiranha と別系統の検証に通してから人がレビューする流れ

4. [AWS「Greenlight」、AI エージェントのルールを起草し形式検証](https://www.infoq.com/news/2026/12/aws-greenlight-agents/) (InfoQ・英語)<br>
   プレビュー版で、文書や実行履歴から規則案を作り、承認した方針はエージェントの外側で強制する設計

5. [Xcode が警告しない SwiftUI の非推奨、1,116箇所を AI に直させた](https://zenn.dev/kzq/articles/swiftui-os27-migration-mcp) (Zenn)<br>
   .background や .foregroundColor など iOS 27.3 世代で非推奨予告の付いた常用モディファイアを、362ファイルのゲームアプリで洗い出した記録

6. [投げていないのに catch に入る、Swift -O でレジスタ x21 が汚れたバグ](https://zenn.dev/takeru/articles/kuku-swift-phantom-throw-x21) (Zenn)<br>
   古い iPad の GPU で音声認識モデルを動かすコードが、最適化ビルドでだけ objc_retain の中で落ちた原因を追う

7. [スレッドのない OS、アクターモデルで並行性を組む](https://www.timdbg.com/posts/dbgos-actor-model/) (HN・英語)<br>
   Rust で一から作る実験的な OS「DbgOS」の作者が、共有状態をなくすため1973年の論文由来のアクター方式を選んだ理由

8. [Rust 製の Pandoc 互換ツール「Weavon」、TeX なしで PDF も出力](https://github.com/weavon/weavon) (HN・英語)<br>
   `pandoc` として呼べばそのまま差し替えられ、テスト6万5千件余りの99.93%が一致、1MB入力で15〜50倍速いという

9. [展開が zstd の最大3倍速い圧縮形式「misa77」](https://github.com/welcome-to-the-sunny-side/misa77/tree/main) (HN・英語)<br>
   一度書いて何度も読む用途に絞り、圧縮の遅さと引き換えに展開速度を稼ぐ LZ 系の設計で、壊れた入力でも安全に止まる

10. [楽天証券の情報漏えい、検証環境の本番データを SQL インジェクションで抜かれる](https://www.techno-edge.net/article/2026/12/04/5908.html) (はてブ)<br>
   第3報で、基幹 DB の更新試験用にステージング環境へ置いた本番データが、WAF の設定漏れを突かれて持ち出されたと説明

11. [天気予報はなぜ2週間先を見通せないのか](https://zenn.dev/wanqiuxu/articles/1e06a7b09fc581) (Zenn)<br>
   DeepMind の GenCast でも越えられない壁を、1963年にローレンツが丸め誤差から見つけたカオスの発見から説明する
