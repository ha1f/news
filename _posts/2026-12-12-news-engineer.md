---
layout: post
title: "OpenAI が GPT-6.3 Astra を公開、はてなブログは128人がなりすまし被害（ソフトウェアエンジニア）"
date: 2026-12-12
profile: engineer
tags: [AI, 開発, セキュリティ, 科学]
serendipity: [11]
article_tags:
  - [AI]
  - [セキュリティ]
  - [セキュリティ, AI]
  - [AI, 開発]
  - [開発]
  - [開発]
  - [開発]
  - [開発]
  - [開発]
  - [開発]
  - [AI, 科学]
---

OpenAI が新しい主力モデル「GPT-6.3 Astra」を公開し、エージェント型コーディングの指標で Claude Fable 5.2 を上回ったと主張。国内でははてなブログの脆弱性から128人のなりすましが判明しました。言語では jank が Clojure の名を受け継ぎ、C++26 は契約機能をめぐって一度差し戻されています。

1. [OpenAI、新しい主力モデル「GPT-6.3 Astra」を公開](https://openai.com/index/introducing-gpt-6-3-astra/) (HN・英語)<br>
   Terminal-Bench 4.1 で67.3%を記録し、1タスクあたりの費用は Fable 5.2 の約10分の1と OpenAI は説明

2. [はてなブログの脆弱性を突かれ、128人がなりすまし被害](https://hatena-announce.hatenastaff.com/entry/2026/12/11/163000) (はてブ)<br>
   入口は外部 URL の中身を取得する機能で、ログイン状態の情報が抜かれた。パスワードとカード番号は対象外

3. [RAG で回答を拒否しても、権限外の文書は LLM に送られていた](https://qiita.com/hakufukusha/items/026a3513812f1dcf74c5) (Qiita)<br>
   検索が古い権限の写しを参照していると、拒否の回答の裏で20回すべて文書が送信されていた120回の実験

4. [AI 駆動開発で仕様書やレビューを足すほど不安定になる理由](https://zenn.dev/karamage/articles/b43b54961559ea) (はてブ)<br>
   9割の精度の工程を5つ直列にすると成功率は約59%、機械的な検証を足せと説く karamage 氏の論考

5. [Clojure の C++ 方言「jank」、名前を ClojureNative に](https://jank-lang.org/blog/2026-12-11-clojurenative/) (HN・英語)<br>
   Clojure Conj 2026 で作者のヒッキー氏から名前を譲られたと開発者が明かし、ベータ前に移行する予定

6. [C++26 の草案、契約機能への反対で初めて差し戻し](https://www.infoq.com/news/2026/12/cpp-26-contracts-objections/) (InfoQ・英語)<br>
   国別投票で否決された後、委員会は契約を外す案を退け、懸念に対処したうえで草案を確定し直した

7. [Java フレームワーク「Quarkus」4.0、2023年以来のメジャー版](https://www.infoq.com/news/2026/12/quarkus-4-0/) (InfoQ・英語)<br>
   動作要件は Java 21 以上になり、Hibernate ORM 8 への移行と HTTP/3 の試験対応が入った

8. [String Catalog で未翻訳と機械翻訳の項目を見分ける](https://zenn.dev/mochiai/articles/string-catalog-translation-review) (Zenn)<br>
   Xcode の進捗率では分からない、人の確認が要る項目を書き出しファイルから拾う手順を実物で示す

9. [macOS を i3 風のタイル型で使う「AeroSpace」](https://github.com/nikitabobko/AeroSpace) (GitHub Trending・英語)<br>
   SIP を切らずに独自の仮想ワークスペースで素早く切り替え、設定は TOML のテキストファイルで書く

10. [Mac で Arch Linux を全画面で動かすアプリ「Underlay」](https://seg6.space/underlay/) (HN・英語)<br>
    M4 Pro での起動は0.75秒、120Hz で描画し、Vulkan 1.4 と OpenGL 4.6 を Mac の GPU で動かす

11. [体外受精に AI が入り込む、効果はまだ分からない](https://www.technologyreview.com/2026/12/11/1152260/ai-is-infiltrating-ivf-we-dont-know-if-its-actually-helping/) (MIT TR・英語/一部会員限定)<br>
    ロンドンの会議で専門家たちは期待を語りつつ、「biocreep」と呼ばれる現象で悪化するおそれも指摘された
