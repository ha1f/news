---
layout: post
title: "iOS のカメラ拒否をすり抜ける脆弱性、まつもと氏はレビューも AI に（ソフトウェアエンジニア）"
date: 2026-12-17
profile: engineer
tags: [AI, 開発, セキュリティ, 科学]
serendipity: [11]
follow_ups: {5: 1}
article_tags:
  - [セキュリティ]
  - [開発, AI]
  - [AI, セキュリティ]
  - [セキュリティ, 開発]
  - [開発, セキュリティ]
  - [開発, AI]
  - [開発]
  - [AI, 開発]
  - [AI, 開発]
  - [開発]
  - [科学]
---

iOS で「許可しない」を押してもカメラ映像を受け取れた脆弱性、CVE-2026-86990 の詳細が公開。Google はサイバー防御専用モデル「Gemini Titanium」を出し、Redis と HashiCorp では侵害の後始末が続く。AI に任せる範囲が広がるほど、守りと検証の仕組みが問われる一日。

1. [iOS でカメラを拒否したアプリが映像を取得、「計測」アプリの権限を流用](https://dbg.re/posts/cve-2026-86990-cmcapture-camera-permission-bypass/) (HN・英語)<br>
   特別な権限の無いサンドボックス内のアプリで再現でき、カメラデーモンが判定に使う持ち主の情報が穴だった

2. [まつもとゆきひろ氏、コードを書かずレビューも AI に任せる理由](https://type.jp/et/feature/32323/) (はてブ)<br>
   新しい Ruby コンパイラの開発で1日最大520件の Issue と PR が届き、人を外す仕組みに至った経緯

3. [Google、サイバー防御専用のモデル「Gemini Titanium」を発表](https://techcrunch.com/2026/12/16/google-launches-titanium-its-first-dedicated-frontier-cyber-model/) (TechCrunch・英語)<br>
   提供は審査を通った一部のパートナーだけで、研究者5組が48時間で100件超のゼロデイを見つけたと Google は主張

4. [Redis の GitHub リポジトリ群にサプライチェーン攻撃、概要と対応指針](https://blog.flatt.tech/entry/redis_cicd_attacked) (はてブ)<br>
   開発者2人のアカウントが乗っ取られ GitHub Actions が悪用された経緯を、GMO Flatt Security が整理

5. [HashiCorp の HCP Terraform、サービス停止から回復](https://www.publickey1.jp/blog/26/hashicorphcp_terraform.html) (Publickey)<br>
   続報（12/10掲載）。12月8日からの侵入疑いの調査を終え、配布ソフトウェアにも問題が無かったと同社が結論

6. [GitHub、エージェントの作業を端末間で引き継ぐ「Agent Host Protocol」](https://www.infoq.com/news/2026/12/github-agent-host-protocol/) (InfoQ・英語)<br>
   エディタやスマホ、クラウドの間で状態を reducer で揃える仕組みで、TypeScript と Rust の実装がある

7. [Cloudflare、エージェント需要で4000万リポジトリに達した Git 基盤の設計](https://www.infoq.com/news/2026/12/cloudflare-git/) (InfoQ・英語)<br>
   Git ホスティング「Artifacts」は90日で5倍に増え、月に約15億回の操作をさばいているという

8. [OpenAI、Codex のプラグイン例を集めたリポジトリ「plugins」](https://github.com/openai/plugins) (GitHub Trending・英語)<br>
   各プラグインは plugin.json のマニフェストに、スキルや MCP の設定、エージェント定義を同梱する構成

9. [AI エージェントに Mac の画面を撮らせる CLI「Peekaboo」](https://github.com/openclaw/Peekaboo) (GitHub Trending・英語)<br>
   MCP サーバーとしても動き、撮った画面についての質問にローカルやリモートのモデルで答えさせられる

10. [サーバーが enum に1ケース足すと一覧が空に、Codable の直し方を検証](https://zenn.dev/mochiai/articles/codable-enum-unknown-case) (Zenn)<br>
   未知の値が1件あるだけで配列全体のデコードが失敗する現象を Swift 6.4.2 で再現し、2つの対処を比べる

11. [米国で80年ぶりに陸生哺乳類の新種、コロラドの小さなトガリネズミ](https://www.colorado.edu/today/2026/12/15/cu-scientists-discover-first-new-land-mammal-us-8-decades) (HN・英語)<br>
   コロラド大ボルダー校のチームがコロラド州南西部の山地で見つけ、同様の未知の種がまだいる可能性を示す
