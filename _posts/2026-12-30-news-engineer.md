---
layout: post
title: "glibc に26年前からの脆弱性、パスワードなしで root に（ソフトウェアエンジニア）"
date: 2026-12-30
profile: engineer
tags: [AI, 開発, セキュリティ, 科学, ハードウェア]
serendipity: [11]
shared_with_main: {2: 1, 3: 2}
article_tags:
  - [セキュリティ, 開発]
  - [セキュリティ, AI]
  - [開発, AI]
  - [ハードウェア, 開発]
  - [開発]
  - [開発]
  - [AI, 開発]
  - [開発]
  - [開発]
  - [開発, AI]
  - [科学]
---

su のエラーメッセージの文字コード指定が、root 権限の奪取につながる。glibc に26年間残っていた脆弱性が公表され、Google は Gemini 4 の2モデルのコードを何者かに複製されたと明かした。開発の道具も動きが速い。Codex は Mac なしで iPhone アプリを試せるようになり、Linux カーネルを1秒足らずでコンパイルする、GPU で動く C コンパイラも現れた。

1. [glibc に26年前からの脆弱性、パスワードなしで root 権限を奪える](https://wakefield.co/research/glibc-local-privilege-escalation) (HN・英語)<br>
   Debian や Ubuntu、RHEL などで再現し、修正は12月8日。発見した脆弱性対策の Wakefield は大半の環境が未対応とみる

2. [Google、Gemini 4 の2モデルのコードを攻撃者に複製される](https://blog.google/innovation-and-ai/technology/safety-security/unauthorized-exfiltration-testing-environment/) (HN・英語)<br>
   侵入は12月24〜25日、従業員の認証情報が絡む脆弱性が入口。顧客データへの不正アクセスの形跡はないという

3. [OpenAI の Codex、Mac なしで iPhone アプリを作って試せるように](https://gigazine.net/news/20261229-codex-iphone-app/) (GIGAZINE)<br>
   クラウド版が対象で、チャット横のプレビューを触りながら修正を頼める。スマホからの指示にも対応

4. [眠っていた 5K iMac を MacBook の外部モニターにする「Retarget」](https://zenn.dev/yhirose/articles/retarget-5k-imac-display) (Zenn)<br>
   Thunderbolt 1本で画面を無圧縮のまま送る自作の無料ソフト。変わった部分だけを送る工夫も解説

5. [12月末の予定だけ翌年になる、原因は日付書式の「YYYY」](https://qiita.com/mzyzk_/items/272264cff52509b75ba0) (Qiita)<br>
   大文字だと暦年でなく「週の年」と解釈されうる。iPhone のショートカットで再現し、yyyy に直して解決

6. [開発ツール管理の「mise」、Homebrew や Nix の領域まで拡大](https://tellme.tokyo/post/2026/12/28/mise-evolution/) (はてブ)<br>
   マシンの初期設定から dotfiles、依存の更新まで担う新機能を、Debian のコンテナと Mac で試した記録

7. [PDF や Office 文書を AI 向けに変換する「MinerU」、4.5 に更新](https://github.com/opendatalab/MinerU) (GitHub Trending・英語)<br>
   Markdown や JSON に書き出す OSS。傾いたスキャンや写真のゆがみを自動で補正できるようになった

8. [AWS の EBS、確保した容量でなく使った分だけ課金するボリューム](https://www.infoq.com/news/2026/12/aws-ebs-adaptive-volumes/) (InfoQ・英語)<br>
   250GB 超の gp3a なら従来の gp3 より最大50%安いと AWS は説明。2つの AZ に同期複製する機能も加わった

9. [処理をすべて GPU で行う C コンパイラ「gpucc」、Linux も起動](https://github.com/kklemon/gpucc) (HN・英語)<br>
   RTX 3090 で SQLite を約0.06秒でコンパイルしたという CUDA 製の実験作。本番利用は非推奨

10. [Ruby 開発者の笹田氏、AI に Ruby 処理系を8個作らせる](https://product.st.inc/entry/2026/12/29/124004) (はてブ)<br>
    VM を使わない構文木方式でどこまで速くなるかを、主に Claude Code で試作して探った STORES での1年の研究

11. [氷はなぜ滑るのか、わずか1mm の滑りで摩擦が大きく減る](https://gigazine.net/news/20261229-why-ice-is-so-slippery/) (GIGAZINE)<br>
    オスロ大などが分子の動きを計算。動き出す前から、氷の表面には液体に似た薄い層があった
