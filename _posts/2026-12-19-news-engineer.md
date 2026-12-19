---
layout: post
title: "Anthropic が検証付き言語 Rattle、CockroachDB はソース非公開へ（ソフトウェアエンジニア）"
date: 2026-12-19
profile: engineer
tags: [AI, 開発, セキュリティ, ビジネス, 科学]
serendipity: [12]
shared_with_main: {1: 3, 2: 1, 8: 4, 11: 8}
article_tags:
  - [開発]
  - [AI]
  - [セキュリティ]
  - [AI, 開発]
  - [AI, 開発]
  - [AI, 開発]
  - [開発]
  - [開発, ビジネス]
  - [開発]
  - [AI, セキュリティ]
  - [開発]
  - [科学]
---

Anthropic が Rust 風の検証付き言語「Rattle」を公開し、Google は軽量モデル「Gemini Helium」を投入。片や CockroachDB は今後のソースを非公開で開発すると表明し、AI 時代のコードの「見せ方」が揺れる一日。エージェントに iPhone を触らせる MCP や日常使いのスキル集も伸びている。

1. [Anthropic、実行バイナリまで検証できる Rust 風言語「Rattle」](https://github.com/anthropics/rattle) (はてブ・英語)<br>
   依存型で機能の正しさまで証明でき、増分ビルドは編集から100ms未満が目標の研究プレビュー

2. [Google、出力トークンを4割減らした軽量モデル「Gemini Helium」](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-helium/) (HN・英語)<br>
   前世代 Hydrogen の後継で、ライブコーディングの費用は最大30%減、Gemini API で即日利用可

3. [1Password の自動入力メニュー、開いたページに氏名やカード番号の一部が漏れる](https://ascii.jp/elem/000/004/462/4462158/) (はてブ)<br>
   Terra Security が「1Leak」と名付けて12月17日に公表した問題で、設定の見直しを促す内容

4. [atama plus のエンジニア、Claude Code の作業をすべて Projects に移した](https://zenn.dev/atamaplus/articles/04f7cca0ef37b0) (Zenn)<br>
   Team プランでも使えるようになった Projects を2週間使い、ターミナルを起動しなくなった理由を紹介

5. [Matt Pocock 氏、毎日使うエージェント用スキル集「skills」を公開](https://github.com/mattpocock/skills) (GitHub Trending・英語)<br>
   Spec-Kit などと違い開発の工程を握らず、どのモデルでも使える小さく組み合わせやすい設計を掲げる

6. [iPhone ミラーリング越しに、エージェントが実機の iPhone を操作する「mirroir-mcp」](https://github.com/jfarcand/mirroir-mcp) (GitHub Trending・英語)<br>
   Claude や Codex がサインイン済みのアプリをタップ・入力し、送信系の操作は人の承認を待つ

7. [打鍵音の大きさが見える macOS のメニューバーアプリを自作](https://zenn.dev/mavericks/articles/typing-noise-monitor-macos) (Zenn)<br>
   静音キーボードでも直らなかった筆者が、Mac のマイクで打鍵の瞬間の音を拾う仕組みを作った

8. [CockroachDB、今後の新バージョンはソースを非公開で開発へ](https://www.cockroachlabs.com/blog/source-code-protection/) (HN・英語)<br>
   Cockroach Labs は LLM がコードを解析しやすくなった安全面の懸念を挙げ、Pebble も対象に含める

9. [LinkedIn、決済系を無停止で Oracle から MySQL へ移す「Database Pin」](https://www.infoq.com/news/2026/12/linkedin-database-pin-migration/) (InfoQ・英語)<br>
   エンティティ単位で読み書き先を固定し、双方向レプリケーションと機能フラグで少しずつ切り替える

10. [OpenAI のナンシー・ワン氏、本番エージェントの難所は認証より認可](https://www.infoq.com/news/2026/12/agent-identity-authorization/) (InfoQ・英語)<br>
   QCon AI NY の基調講演で、委任のたびに範囲が狭まるタスク単位の権限付与などを論じた

11. [Railway、静的 Web サイトのホスティングを無料で提供](https://www.publickey1.jp/blog/26/webrailwayweb.html) (Publickey)<br>
   世界28拠点に Rust と WebAssembly で自前 CDN を組み、転送料金がかからないことが無料の根拠

12. [ガラスは磨くより粗くした方が滑る、鍵は静電気](https://gigazine.net/news/20261218-static-electricity-surfaces-slippery/) (GIGAZINE)<br>
   アムステルダム大学などの研究で、極めて乾燥した環境では表面を粗くすると摩擦が約30%減った
