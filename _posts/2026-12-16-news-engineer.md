---
layout: post
title: "iOS ゼロデイ「Hotd0g」公開、Go は LLM 製の貢献に方針（ソフトウェアエンジニア）"
date: 2026-12-16
profile: engineer
tags: [AI, 開発, セキュリティ, 科学, ハードウェア]
serendipity: [11]
article_tags:
  - [セキュリティ]
  - [開発, AI]
  - [開発, AI]
  - [AI, 開発]
  - [AI]
  - [開発]
  - [開発]
  - [開発]
  - [ハードウェア, 開発]
  - [ハードウェア]
  - [科学]
---

iOS 15 から最新の 27.3 RC まで届くゼロデイ「Hotd0g」が、修正を待たずに公開された。Go チームは LLM が書いた投稿の急増に方針で応え、GitHub は PR にエージェントの検証結果を添える場所を用意。AI と開発の境目を引き直す話が並ぶ一日。

1. [研究者、iOS 15〜27.3 に効くゼロデイ「Hotd0g」を公開](https://github.com/lostfnm/hotd0g) (HN・英語)<br>
   Apple への7月の報告から約5カ月未修正のまま、ショートカットと写真の2つの不具合を連鎖させ他アプリのデータに届く

2. [Go チーム、LLM が書いたコントリビューションへの方針を示す](https://go.dev/blog/llm-era) (HN・英語)<br>
   変更提案は前年同期の2倍超、気軽な投稿は3倍に増えたのに、取り込まれる率は半分に落ちた

3. [GitHub、PR にエージェントが検証結果を添える「Artifacts」タブ](https://blog.github.com/changelog/2026-12-15-pull-request-artifacts-public-preview/) (はてブ・英語)<br>
   Markdown か HTML の添付をコミット単位でひも付け、UI の前後比較などを PR の上で見せられる

4. [Sakana AI、コーディングエージェント「Sakana Code」をオープンソースで公開](https://www.itmedia.co.jp/aiplus/article/2612/15/2000004039/) (はてブ)<br>
   自社モデル Fugu 向けに調整し、コアと CLI は Apache 2.0。まず macOS と Linux で使える

5. [Mac の Apple Intelligence を止めてモデルも消す「RemoveMacAI」](https://github.com/omlahore/RemoveMacAI) (GitHub Trending・英語)<br>
   Swift 製のアプリと CLI で、分析や広告の停止まで含め、どの変更も実行前に見せて元に戻せる

6. [自作 Mac アプリの許可が再ビルドで外れる問題、固定の自己署名で解決](https://zenn.dev/haruto_miyai/articles/mac-app-signing-permissions) (Zenn)<br>
   ad-hoc 署名だと毎回別アプリ扱いになるため、SHA-1 で証明書を指定する署名スクリプトを用意した

7. [Microsoft、PC 版 Xbox アプリを Rust で書き直しメモリ70%減](https://gigazine.net/news/20261215-xbox-pc-app/) (GIGAZINE)<br>
   11月に起動を60%速めた後の書き直しで、開発版は1.7秒で起動。Xbox Insider で先に試せる

8. [Cloudflare、DNS の設定変更でゾーン全体を作り直さないように](https://www.infoq.com/news/2026/12/cloudflare-targeted-dns-builds/) (InfoQ・英語)<br>
   更新が要るレコードだけを選んで反映し、Zone Builder のピークのメモリは79GiBから12GiBに

9. [CUDA のバイナリをそのまま AMD の GPU で動かす「AMDA」](https://github.com/cleett/amda) (HN・英語)<br>
   ROCm を使わず Linux の /dev/kfd を直接扱う Rust 製の実行環境で、llama.cpp では ROCm 比最大1.28倍

10. [RISC-V の命令セット、ISO/IEC の国際標準に](https://www.publickey1.jp/blog/26/risc-visoiec.html) (Publickey)<br>
   ISO/IEC 26791 の2文書が加盟国の投票で全会一致。政府調達や車載・医療の長寿命システムで採りやすくなる

11. [漢方の「クズ」、飲みすぎそうな日に飲むと大量飲酒が減る](https://gigazine.net/news/20261215-kudzu-help-stop-binge-drinking/) (GIGAZINE)<br>
   UCSF の研究チームが第2b相のランダム化試験で確かめ、American Journal of Psychiatry に掲載
