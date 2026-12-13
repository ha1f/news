---
layout: post
title: "大学などの証明書14万件が一斉失効へ、MediaTek の Wi-Fi ドライバにも穴（ソフトウェアエンジニア）"
date: 2026-12-13
profile: engineer
tags: [AI, 開発, セキュリティ, 科学, ハードウェア, 社会]
serendipity: [10]
shared_with_main: {1: 7}
article_tags:
  - [セキュリティ]
  - [セキュリティ]
  - [開発, AI]
  - [AI, 開発]
  - [開発]
  - [開発]
  - [社会]
  - [開発]
  - [ハードウェア, 開発]
  - [科学]
---

大学や病院のサーバー証明書約14万3000件が、12月19日までに一斉失効へ。MediaTek の Wi-Fi ドライバにも認証回避の穴が見つかり、年の瀬のインフラ担当は忙しい週末に。AI エージェントが量産する PR やスキルの扱い方、FPGA で OCaml を動かす遊び心まで、開発の現場の工夫が並ぶ。

1. [セコムの CA に不備、NII の UPKI 証明書が一斉失効へ](https://certs.nii.ac.jp/news/20261212) (はてブ)<br>
   シリアル番号が予測可能な方法で生成されていたと Mozilla が判断し、11月5日以前に発行された分を12月19日までに失効する

2. [MediaTek の Wi-Fi AP ドライバ、WPA2/WPA3 の認証を回避できる脆弱性](https://www.openwall.com/lists/oss-security/2026/12/12/5) (HN・英語)<br>
   対象は MediaTek 独自の非 OSS ドライバ mt_wifi で、SAE の鍵の復元や認証前の DoS も oss-security に報告された

3. [Ubie の鹿野氏、Claude Code が作る大量の PR を人が理解する工夫](https://speakerdeck.com/tonkotsuboy_com/index-024f6081-d8bb-42a4-9b5c-49b2815a5868) (はてブ)<br>
   解説動画を作る自作スキルや gh stack での PR 分割、AI への指摘を lint ルール化するなど7つの手を Zennfes で紹介

4. [スキルの description を絞ると、無駄な呼び出しが12回中8回から0〜1回に](https://qiita.com/chooser/items/50ad9f054d528f2fc51f) (Qiita)<br>
   Claude Code のスキルを108回試した検証で、呼ばれた回のコストは呼ばれない回の約2.2倍、不要な依頼の合計コストは35〜47%減った

5. [FINOS CALM、アーキテクチャを JSON で版管理してエージェントに検証させる](https://www.infoq.com/articles/architecture-as-code-finos-calm/) (InfoQ・英語)<br>
   図の代わりに JSON Schema と Spectral のルールで設計を記述する手法で、スキーマを書く手間や道具の未成熟といった課題も挙げる

6. [AWS、Envoy をそのまま使えるロードバランサーを正式提供](https://www.infoq.com/news/2026/12/elb-envoy-generally-available/) (InfoQ・英語)<br>
   顧客の VPC 内の Nitro 分離インスタンスで動き、既存の xDS 制御プレーンや拡張を残したままパッチ適用とスケールを AWS が担う

7. [Mozilla、iOS 版 Firefox が今も Gecko を使えない理由を説明](https://gigazine.net/news/20261212firefox-on-ios/) (GIGAZINE)<br>
   EU の DMA と日本のスマホ新法で WebKit 以外が認められた後も正式公開に至らない背景と、Apple が課す条件を整理している

8. [Swift と AppKit で作った macOS ネイティブのテキストエディタの設計メモ](https://zenn.dev/usemacpad/articles/e1c3efefeae0b3) (Zenn)<br>
   1GB 超の UTF-8 ログを固まらずに開くための mmap と、構文解析の Tree-sitter をどう組み込んだかを開発者 MacPad が書く

9. [OCaml のバイトコードをそのまま命令セットにした CPU「Zinc」を FPGA で](https://www.tunbury.org/2026/12/02/zinc-fpga/) (HN・英語)<br>
   Hardcaml で CPU を書き、12日で改変なしの OCaml 5.5.2 のトップレベルが Nexys A7 ボード上で動いた製作記

10. [MIT Technology Review、2027年の10大技術に惜しくも漏れた4つの技術](https://www.technologyreview.com/2026/12/11/1152143/2027-breakthroughs-organ-preservation-tech/) (MIT TR・英語/一部会員限定)<br>
   1月12日発表のリスト選考で外れた候補で、豚の腎臓を1年超保存した実験などの臓器保存技術が筆頭に挙がる
