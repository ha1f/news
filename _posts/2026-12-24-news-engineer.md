---
layout: post
title: "普通の Rust が GPU で CUDA ライブラリ超え、「お名前.com」はまた不正アクセス（ソフトウェアエンジニア）"
date: 2026-12-24
profile: engineer
tags: [AI, 開発, セキュリティ, 科学]
serendipity: [11]
article_tags:
  - [AI, 開発]
  - [開発]
  - [セキュリティ]
  - [開発, AI]
  - [AI, 開発]
  - [開発]
  - [開発]
  - [開発]
  - [開発]
  - [開発]
  - [科学]
---

Claude Code の生みの親ボリス・チェルニー氏が「ソフトウェアのシンギュラリティ」を語り、Rust は CPU 向けの書き方のまま GPU で CUDA のライブラリを抜いた。国内では「お名前.com」が、全サーバー再開の翌日にまた不正アクセス。Rust 製ツールへの乗り換えや CI の節約術など、手元の開発を速く安くする話もそろった。

1. [Claude Code の生みの親「ソフトウェアのシンギュラリティに入りつつある」](https://borischerny.com/ai/2026/12/21/software-singularity.html) (HN・英語)<br>
   Anthropic のボリス・チェルニー氏が、機械語から AI への指示までの歴史を「作る手間」の減り方でたどる

2. [普通の Rust コードが、最適化された CUDA ライブラリを GPU で上回る](https://www.vectorware.com/blog/beating-cuda-with-ordinary-rust/) (HN・英語)<br>
   VectorWare が NVIDIA の GPU 5機種で CUDASW++ と比べ、4〜18%速かった。CPU 用コードの直し方も載る

3. [「お名前.com」、全サーバー再開の翌日にまた不正アクセス](https://smhn.info/202612-onamae-sd-plan-unauthorized-access-password-reset) (はてブ)<br>
   今度は共用サーバーの SD プランが対象で、FTP やメールのパスワードは暗号化を解かれるおそれがある

4. [Expo の開発チーム、AI エージェント向けのアプリ開発基盤「Exact」を公開](https://www.infoq.com/news/2026/12/exact-cross-platform-apps/) (InfoQ・英語)<br>
   画面は独自言語 Contract、処理は Rust か TypeScript で書き、iOS では UIKit の部品として動く

5. [GitHub の「Copilot Fusion」、役割ごとにモデルを使い分けて費用を削減](https://www.infoq.com/news/2026/12/copilot-fusion-orchestration/) (InfoQ・英語)<br>
   作業の進め方と推論の深さも自動で選ぶ仕組みで、Claude Code と比べた1タスクの費用の調査結果も載る

6. [型チェックと Lint、整形を Rust 製に替え、検査が6分から1分半に](https://zenn.dev/zozotech/articles/015c191f0ae8b8) (Zenn)<br>
   約8000ファイルの Next.js 開発で tsrs・Oxlint・Oxfmt を試し、ESLint は一部残すのが現実的と判断

7. [普段使いの Mac に CI 専用ユーザーを作り、GitHub Actions を裏で動かす](https://zenn.dev/yusuga/articles/macos-self-hosted-runner-user) (Zenn)<br>
   単価の高い macOS ランナーの代わりに手元の Mac を使い、開発用の認証情報は CI から切り離す構成

8. [横に流れるタイル型ウィンドウマネージャー「Defi」、macOS 向けに登場](https://github.com/qeude/Defi) (GitHub Trending・英語)<br>
   Linux の Niri に着想を得たベータ版で、システム保護の SIP を切らずに使え、設定は TOML で書ける

9. [iOS の EPUB リーダー、縦書きのため WebView から CoreText へ移行](https://zenn.dev/yuedureader/articles/7b5e1bb77ed887) (Zenn)<br>
   OSS の「Yuedu」の開発者が、章の切り替えで空白ページが出るなど WKWebView で困った点を振り返る

10. [Amazon Aurora DSQL、ナノ秒単位で過去の状態に復元可能に](https://www.publickey1.jp/blog/26/amazon_aurora_dsql.html) (Publickey)<br>
   AWS の分散データベースで35日前まで戻せるが、復元先は既存と別の新しいクラスタになる

11. [人の脳は、ロボット製の「第3の親指」にほぼ瞬時に慣れる](https://gigazine.net/news/20261223-brain-adapts-to-robotic-third-thumb/) (GIGAZINE)<br>
   ケンブリッジ大などの実験で、小指の横に着けて足の指で操る装置の感触を脳がどう扱うかを調べた
