---
layout: post
title: "MCP の仕様更新、毎年3月と9月の定例に（ソフトウェアエンジニア）"
date: 2026-11-30
profile: engineer
tags: [AI, 開発, セキュリティ, ビジネス, 社会]
serendipity: [10]
article_tags:
  - [AI, 開発]
  - [AI, 開発]
  - [AI, 開発]
  - [開発]
  - [開発]
  - [開発]
  - [開発, セキュリティ]
  - [開発]
  - [開発]
  - [ビジネス, 社会]
---

MCP の仕様更新が、毎年3月と9月の定例リリースに変わる。Xcode 27 に入ったエージェント向けスキルを外へ持ち出す検証や、Apple container で compose を動かす手順の更新もそろい、開発環境の足場を固め直す話題が多い一日。後半はフェイルオーバーと輻輳制御、そして欧州の規制に止められた1ユーロのメール箱。

1. [MCP 仕様の更新、毎年3月と9月の定例リリースに](https://www.publickey1.jp/blog/26/mcp39.html) (Publickey)<br>
   策定元の AAIF が8カ月前の計画立案から逆算する日程を示し、次回は2027年3月30日

2. [Xcode 27 のエージェント用スキルを Claude Code と Codex に渡して比べる](https://zenn.dev/mochiai/articles/e1e895e2c75e20) (Zenn)<br>
   書き出したスキルは15件で、スキル固有の決まりは渡した側のエージェントだけが守った

3. [Foundation Models でオンデバイス AI を組み込んで学んだ6つのこと](https://qiita.com/shinshichirou/items/abd1d59aad2f709cafba) (Qiita)<br>
   Markdown エディタ InstantSlate の開発者が、約30億パラメータのモデルを安全に使うために決めた設計ルール

4. [1GB 超の暗号化動画を一時ファイルなしでシーク再生する](https://zenn.dev/yangworks/articles/89d866d593c36a) (Zenn)<br>
   丸ごと復号して tmp に書き出す方式が大容量で破綻する理由と、AVAssetResourceLoader での回避策

5. [Apple container で docker compose、DNS 名と SSH で手順が簡単に](https://zenn.dev/7kaji/articles/a9e056ced5f0c1) (はてブ)<br>
   container 1.7.1 でも本体は compose 非対応だが、machine の DNS 名で自作の転送スクリプトが不要に

6. [Neon をフォークし Postgres 18・19 に対応させた「Peat」](https://github.com/Zabaca/peat) (HN・英語)<br>
   Neon の公開リポジトリが2025年に新版の取り込みを止めたため、Kubernetes オペレーター付きで引き継いだ

7. [AWS、複数アカウントの IAM ロールへの人のアクセスを一元管理](https://www.infoq.com/news/2026/11/aws-centralized-workforce-access/) (InfoQ・英語)<br>
   新機能 Account Access Manager は、Identity Center の窮屈さと各アカウント個別設定の手間の間を埋める

8. [フェイルオーバーは普段から使わないと、いざという時に動かない](https://bencane.com/posts/2026-11-25-failover-often/) (HN・英語)<br>
   待機系では接続の陳腐化や認証情報の期限切れが、ヘルスチェックをすり抜けて眠り続けるという指摘

9. [Fastly の奥一穂氏、HTTP をさらに速くする新しい輻輳制御を解説](https://speakerdeck.com/kazuho/http-no-saranaru-kousokuka-o-sasaeru-atarashii-fukusou-seigyo-gijutsu) (はてブ)<br>
   H2O の主開発者が347枚のスライドで、HTTP/3 で接続遅延を縮めた先の課題を追う

10. [月1ユーロのメール箱を作ったのに売れない、欧州の NIS2 が壁に](https://www.jannis.io/why-i-cant-sell-you-a-eur1-email-inbox/) (HN・英語)<br>
   Ghost ホスティング Magic Pages の運営者が、顧客23人の要望で作ったのに25カ国への届け出が必要になった経緯
