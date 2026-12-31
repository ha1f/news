---
layout: post
title: "Rust のビルドを最大3.9倍速くする改造コンパイラ、Ladybird は Windows 版を公開（ソフトウェアエンジニア）"
date: 2026-12-31
profile: engineer
tags: [AI, 開発, セキュリティ, 科学, ハードウェア]
serendipity: [11]
article_tags:
  - [開発]
  - [開発]
  - [開発]
  - [ハードウェア, 開発]
  - [開発]
  - [開発]
  - [セキュリティ, AI]
  - [セキュリティ, AI]
  - [開発, AI]
  - [開発]
  - [科学]
---

独自エンジンのブラウザ Ladybird に、Windows 版のアルファが登場。Rust のビルドを最大3.9倍速くする改造コンパイラや、33年ぶりかもしれない FFT の演算回数削減も公開された。大晦日は、速さを掘り下げた話が目立つ。

1. [独自エンジンのブラウザ「Ladybird」、Windows 版アルファを公開](https://ladybird.org/posts/windows-alpha/) (HN・英語)<br>
   要望の多さから予定を前倒し。対応は x64 の PC のみで、安全性はまだ保証しない段階

2. [Rust のフルビルドを2.3〜3.9倍速くする改造コンパイラ「rustc-brr」](https://github.com/eisbaw/rustc-brr) (HN・英語)<br>
   代償はできたプログラムの実行が遅くなること。Arm の Linux 機1種だけで測った研究用のコード

3. [Optuna の開発経験者、FFT の演算回数を「33年ぶり」に削減か](https://zenn.dev/genf740/articles/ef51af57052140) (Zenn)<br>
   主要項の係数を8/3から7/3に。FFTW に組み込むと M3 Max で約7〜21%短縮した

4. [Java を CPU で直接動かす ARM の旧機能「Jazelle」を解析](https://fractalfir.github.io/generated_html/jazelle.html) (HN・英語)<br>
   初代 Raspberry Pi の B+ を使い、文書化されていない9つの処理の挙動まで調べている

5. [SwiftUI の短い日本語、最大文字サイズでも文節で改行させる](https://qiita.com/25h/items/5f5a11efd6138864b766) (Qiita)<br>
   見えない文字で語をつなぐ手は見出しで効かず、改行位置を決める関数と Layout を自作した

6. [Terraform で検証環境を削除、94件のはずが実は201件だった](https://zenn.dev/harieshokunin/articles/terraform-destroy-staging-teardown) (Zenn)<br>
   件数がずれたのは出力に埋もれたエラーのせい。Claude は読む役、実行は人という分担も紹介

7. [Claude が書いた暗号の研究ノート、「証明済み」に不備の指摘](https://gigazine.net/news/20261230-anthropic-crypto-dump/) (GIGAZINE)<br>
   Anthropic が公開した222件を Symbolic Software が調べ、特に問題のある10件を挙げた

8. [攻撃する AI を終わりのない迷路に誘い込むおとり「Trapman」](https://github.com/colombo-77/trapman) (HN・英語)<br>
   架空の運送会社の社内網を装い、手がかりを小出しにして相手の時間とトークンを使わせる

9. [AI に頼んで動画やゲームを作る描画エンジン「raea」](https://github.com/shinyobjectz/raea) (GitHub Trending・英語)<br>
   映像を TypeScript のコードで記述し、手元の GPU で描画。Claude Code や Codex から使える

10. [Uber、750ペタバイトのデータ基盤を止めずにクラウドへ移行](https://www.infoq.com/news/2026/12/uber-data-lake-migration/) (InfoQ・英語)<br>
    自社設備の Hadoop から Google Cloud へ3年がかり。両方を並行して動かす構成が鍵になった

11. [泥をまとうタイの新種のクモ、妖怪「泥田坊」から命名](https://gigazine.net/news/20261231-cryptothele-dorotabo-spider/) (GIGAZINE)<br>
    オランダの博物館の研究員らがプーケットの森などで採集。妖怪は一つ目だが、クモの目は八つ
