---
layout: post
title: "HashiCorp の侵害が HCP Terraform に及び停止、SQLite は人間だけの版を終える（ソフトウェアエンジニア）"
date: 2026-12-10
profile: engineer
tags: [AI, 開発, セキュリティ, 社会]
serendipity: [10]
follow_ups: {1: 1}
article_tags:
  - [セキュリティ]
  - [開発]
  - [AI, セキュリティ]
  - [セキュリティ]
  - [AI, 開発]
  - [AI, 開発]
  - [開発]
  - [開発]
  - [開発]
  - [社会]
---

HashiCorp の侵害が HCP Terraform 本体に及び、サービスを止める事態に。SQLite は AI のバグ報告に押されて「人間だけで書いた版」を終え、英 AISI はオープンウェイトの Kimi K3.1 Pro が Claude Mythos 5 並みの攻撃能力に届いたと報告しました。守る側も攻める側も AI 前提で動き出した一日です。

1. [HashiCorp、HCP Terraform にも不正アクセスでサービスを停止](https://discuss.hashicorp.com/t/hcsec-2026-64-security-update-regarding-hashicorp-ci-systems-updated-december-9-2026/78844) (HN・英語)<br>
   続報（12/8掲載）。12月9日の更新で SaaS 版を一時停止、Vault や Terraform のセルフホスト版と配布済みリリースは影響なしと説明

2. [人間だけで書いた SQLite は v3.54.1 が最後に](https://forest.watch.impress.co.jp/docs/serial/yajiuma/2163101.html) (はてブ)<br>
   開発者の Hipp 氏によれば、AI が書いたバグ報告が1日40件を超える日もあり、チームも修正案づくりに AI を使い始めた

3. [英 AISI「Kimi K3.1 Pro は攻撃演習で Claude Mythos 5 並み」](https://www.aisi.gov.uk/blog/kimi-k3-1-pro-performs-comparably-to-claude-mythos-5-on-our-new-cyber-ranges) (HN・英語)<br>
   Moonshot AI のモデルで、この水準に届いたのはオープンウェイトで初めて。最先端との差は4〜7カ月という7月の見積もりを維持

4. [Windows Update 12月版、修正は過去最多の1541件](https://gigazine.net/news/20261209-windows-update/) (GIGAZINE)<br>
   悪用済み2件と公開済み2件のゼロデイを含み、OpenAI のモデル「Daybreak」で見つかった脆弱性も修正対象に入った

5. [Uber、エージェントのスキルが本当に効くかを比べて測る](https://www.infoq.com/news/2026/12/uber-agent-skills/) (InfoQ・英語)<br>
   同じプロンプトをスキルあり・なしで走らせ、どちらか伏せた審査役が判定。指示を一部抜いた版でも効き目を確かめる

6. [PayPal の MCP ゲートウェイ、約200サーバーのツールを一元化](https://www.infoq.com/news/2026/12/paypal-mcp-gateway-tool/) (InfoQ・英語)<br>
   3,318個のツールへの認可と発見を1か所にまとめ、意味検索でモデルに見せるツール定義を減らす設計で、呼び出しは360万回に

7. [TypeScript 7（tsgo）を半年、本番のバックエンドで使った記録](https://zenn.dev/luup_developers/articles/server-kuri-tsgo-20261209) (Zenn)<br>
   Luup の事例。プレビュー版でビルドは約5倍速かったが型エラーが300件超、正式版の RC では直す箇所が1つに減った

8. [Chatwork、数百 Pod の入れ替えを最悪30分超から約2分に](https://zenn.dev/kubell/articles/24ee426fe76eca) (Zenn)<br>
   ALB の確認間隔の不具合、init コンテナでのコピー、停止前の sleep 60 の3点を直した。調査の大半は Claude Code に任せた

9. [visionOS で空間に固定したパネルが飛ぶ原因を実機で追う](https://zenn.dev/studist/articles/visionos-worldanchor-relocalization) (Zenn)<br>
   スタディストの開発者が、座標系の原点が再定義される時機のずれを WorldAnchor で合わせ直した経緯を3か月分まとめた

10. [$3 の古着 T シャツにあった Microsoft の URL を取得して復活](https://defyallchallenges.com/) (HN・英語)<br>
   2007年の Visual Studio 広告キャンペーンのドメインで、失効したまま空いていたのを見つけた人が登録し、ページを作り直した
