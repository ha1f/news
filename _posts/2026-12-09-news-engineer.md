---
layout: post
title: "Copilot Fusion がエージェント指標で首位、Cloudflare は CLI「cf」1.0（ソフトウェアエンジニア）"
date: 2026-12-09
profile: engineer
tags: [AI, 開発, セキュリティ, デザイン]
serendipity: [11]
follow_ups: {8: 1}
article_tags:
  - [AI, 開発]
  - [開発]
  - [開発]
  - [開発]
  - [開発, セキュリティ]
  - [AI, 開発]
  - [AI, 開発]
  - [AI, セキュリティ]
  - [開発]
  - [AI, 開発]
  - [AI, デザイン]
---

GitHub の Copilot Fusion が、ターンごとにモデルを選び分けてコーディングエージェントの指標で首位に。Cloudflare は2,900超のコマンドを持つ CLI「cf」1.0 を正式公開し、どちらも「エージェントに使わせる前提」の道具が前に出た1日。足元では Claude Code の挙動や Anthropic の利用規約改定など、AI 開発ツールの運用面の話題も続く。

1. [GitHub「Copilot Fusion」、コーディングエージェント指標で首位に](https://blog.github.com/ai-and-ml/copilot-fusion-1-among-coding-agents-at-one-third-the-cost/) (HN・英語)<br>
   ターンごとに使うモデルと推論量を自動で選ぶ仕組みで、Claude Code の約3分の1の費用。全 Copilot プランで正式提供

2. [Cloudflare の新 CLI「cf」1.0 が正式版、既定の CLI に](https://developers.cloudflare.com/changelog/post/2026-12-08-general-availability/) (HN・英語)<br>
   API スキーマから生成した2,900超のコマンドが JSON を返し、--dry-run 付きでエージェントからも扱いやすい設計

3. [Datadog、PostgreSQL プロキシ「PG Proxy」をオープンソース化](https://www.publickey1.jp/blog/26/postgresqlpg_proxydatadog.html) (Publickey)<br>
   PgBouncer・HAProxy・Envoy の組み合わせを Go 製の1本に置き換え、社内では月4兆件を処理している

4. [壊れる2PCと壊れない2PC、Spanner や TiDB は何が違うのか](https://bootjp.me/2026/12/09/broken-and-safe-2pc) (はてブ)<br>
   hacomono の bootjp 氏が、障害時に参加者の結果が食い違う実装例から、各 DB が決定を一致させる工夫まで追う

5. [GitHub App の「Single file」パーミッションが地味に便利](https://zenn.dev/tmknom/articles/github-single-file-permission) (Zenn)<br>
   別リポジトリを Actions から書き換えるとき、contents: write より狭く特定ファイルだけに権限を絞れる

6. [Anthropic、エージェントのハーネスで「もう要らない補強」を解説](https://claude.dev/blog/unhobbling-agent-harnesses/) (はてブ・英語)<br>
   「作業を見直せ」のような検証の指示は Opus 5 以降では費用を増やすだけとし、点検用コマンド2つも公開

7. [Claude Code、ユーザーのトークンで Anthropic 宛てのバグ報告を下書き](https://gigazine.net/news/20261208-claude-code-bug-report/) (GIGAZINE)<br>
   頼んでいない下書きを作る機能が既定で有効だと X のユーザーが指摘し、HN でも議論に

8. [Anthropic、広く使われる暗号の破り方を Claude で研究するのを禁止](https://techcrunch.com/2026/12/08/anthropic-bans-use-of-claude-to-research-vulnerabilities-in-widely-used-encryption/) (TechCrunch・英語)<br>
   続報（12/6掲載）。利用規約を改め、Opus 5.5 などに安全策を導入。影響は Opus のセッションの0.006%未満と見込む

9. [Xcode を使わず Neovim で iOS アプリを開発する](https://zenn.dev/dev_shimada/articles/lazyvim-ios-dev) (Zenn)<br>
   sourcekit-lsp・xcodebuild.nvim・nvim-dap を組み合わせ、補完からビルド、デバッグまでを揃えた構成

10. [PR に添える画面のスクショを Claude Code に撮らせる](https://zenn.dev/luup_developers/articles/ios-zuohan-20261208) (Zenn)<br>
   Luup の iOS エンジニアが、ライト・ダーク両方の撮影や深い画面への遷移をスキルで自動化した手順

11. [Google の画像モデル「Nano Banana 3」、画像をレイヤーに分けて編集](https://techcrunch.com/2026/12/08/googles-new-image-model-nano-banana-3-brings-non-destructive-editing-chops-with-support-for-layers/) (TechCrunch・英語)<br>
   物体を切り出して周囲を崩さず直せ、透過背景にも対応。Gemini アプリや AI Studio、Figma で使える
