---
layout: post
title: "Anthropic だけ除外するライセンスに支持、Opus の拒否報告も（ソフトウェアエンジニア）"
date: 2026-12-20
profile: engineer
tags: [AI, 開発, 科学, ハードウェア]
serendipity: [10]
follow_ups: {3: 1}
article_tags:
  - [AI, 開発]
  - [AI]
  - [AI, 開発]
  - [AI, 開発]
  - [AI, 開発]
  - [AI, ハードウェア]
  - [AI, 開発]
  - [開発]
  - [開発]
  - [科学]
---

Anthropic が公開ユーザーの AI 研究に制限をかけると発表し、開発者の反発が HN を埋めた週末。Anthropic だけを除外する MIT 風ライセンスに1500超のポイントが集まり、生物系の解析コードまで拒まれたという研究者の報告も続く。一方で、エージェントに書かせたコードをどう検証し、どうレビューするかという実務の話も厚い。

1. [Anthropic だけを除外する MIT 風ライセンス「MITNC-1.0」](https://github.com/the-shop/mitnc) (HN・英語)<br>
   Anthropic が12月18日に次期 Opus から事前学習研究を制限すると発表したことへの反発で、同社のクローラーや学習にも権利を与えない

2. [Opus 5.5、生物系に関わるコードを軒並み拒否と研究者が報告](https://news.ycombinator.com/item?id=50968353) (HN・英語)<br>
   健常者の血液細胞データを解析する博士研究員が、数日前から安全機構の [bio] 判定でセッションを止められるようになったと訴える

3. [50万行のコンパイラを LLM に書かせた作者が考える、検証済み処理系の行方](https://gfx.hatenablog.com/entry/2026/12/19/224758) (はてブ)<br>
   続報（12/19掲載）。自作言語 Wado の作者が Rattle を受けて、処理系を LLM ベンダーだけが作る時代になるのかを Claude と議論した考察

4. [Google、Gemini API を正しく書かせるエージェント用スキル集「gemini-skills」](https://github.com/google-gemini/gemini-skills) (GitHub Trending・英語)<br>
   Google の評価では、スキルを足すと正しい API コードの生成率が Gemini 3 Flash で87%、3.1 Pro で96%まで上がった

5. [1万行の PR を図からレビューする「Whiteboard」](https://whiteboard.build/) (HN・英語)<br>
   YC W26 の新興企業で、エージェントの作業ログと根拠を図に結び付け、Rust 製の AST 差分で変更のない部分を畳む

6. [RTX 3090 1枚で、VRAM に載らない95B の MoE を毎秒108トークン](https://github.com/V3sr/chonk.cpp) (HN・英語)<br>
   llama.cpp 向けの CUDA 拡張「chonk.cpp」が、よく使うエキスパートを VRAM に残し PCIe 転送と計算を重ねて速度を出す

7. [TensorFlow が事実上のメンテナンスモードへ、コミュニティ運営者が振り返る11年](https://zenn.dev/ohtaman/articles/goodbye-tensorflow) (Zenn)<br>
   12月9日の TensorFlow 2.22 の告知で今後はバグ修正とセキュリティ対応に絞ると明記され、TFUG Tokyo 運営者が年表でたどる

8. [約4万件の写真を並べる iOS アプリで、キャッシュがあるのにサムネイルが遅かった理由](https://zenn.dev/agapovms/articles/7b411963b35c51) (Zenn)<br>
   同じ actor 内で読み出しとデコードを順に処理していたのが原因で、nonisolated への切り出しと先読みの優先度昇格で直した

9. [macOS が隠すディスプレイ設定をまとめたメニューバーアプリ「Crisp」](https://github.com/didriksg/Crisp) (GitHub Trending・英語)<br>
   外部モニターの HiDPI 化や DDC での輝度・音量調整を無料で提供する、BetterDisplay や Lunar のオープンソース代替

10. [テスラバルブを半導体上に再現し、電子の流れを一方向に](https://gigazine.net/news/20261219-electron-tesla-valve/) (はてブ)<br>
   ロシアの研究チームが、1920年に特許化された可動部のない弁で逆方向の抵抗を最大40倍にし、電子が流体のように振る舞うことを裏付けた
