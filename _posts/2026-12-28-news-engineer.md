---
layout: post
title: "「型があれば AI は賢く書ける」に実験で疑問符、証明付き新言語「Bend 2」も（ソフトウェアエンジニア）"
date: 2026-12-28
profile: engineer
tags: [AI, 開発, 科学]
serendipity: [10]
article_tags:
  - [開発, AI]
  - [開発, AI]
  - [開発]
  - [AI, 開発]
  - [開発]
  - [開発, AI]
  - [開発]
  - [開発]
  - [AI, 開発]
  - [科学, AI]
---

「型があれば AI エージェントは賢く書ける」という通説に、開発会社 Evil Martians の実験が疑問符を付けた。人が書いた「法則」に AI が証明を付ける新言語「Bend 2」も登場。Mac では M6 の学習性能を引き出す Swift 製エンジンや、SteamOS をそのまま動かすアプリが登場した。

1. [静的型付けは AI エージェントの正答率を上げない、Evil Martians が検証](https://www.infoq.com/news/2026/12/types-make-agents-no-better/) (InfoQ・英語)<br>
   開発会社の同社が Ruby で4モデルを試すと、型ツールが作業時間の20〜28%を占めた

2. [人が「法則」を書き、AI が証明を付ける新言語「Bend 2」](https://www.infoq.com/news/2026/12/bend-formal-autoresearch-loops/) (InfoQ・英語)<br>
   Python 風の構文で CPU と GPU の両方に対応し、法則を破る変更はコンパイルで弾かれる

3. [JSON の構文解析を丸ごと GPU で並列化する、Rust での実装解説](http://chunkofcoal.com/posts/gpu-json/) (HN・英語)<br>
   カンマが文字列の内か外かという逐次的な判定を並列処理に直す手順を、6段階に分けて示す連載の初回

4. [M6 Mac の LLM 学習を MLX の2倍超にする Swift 製エンジン「WholeChip」](https://github.com/RavenscarAI/WholeChip) (HN・英語)<br>
   Ravenscar AI が GPU の8ビット演算を活用し、16GB の Mac mini で小型モデルを学習させた自社計測

5. [Valve の SteamOS を Mac の仮想マシンで動かす「FX Steam Launcher」](https://github.com/fxgl/steamac) (GitHub Trending・英語)<br>
   Apple シリコンと macOS 15 以降が対象で、Windows 用ゲームは Proton と FEX を通して起動する

6. [80画面の Flutter アプリ、Codex が一晩で Swift と Kotlin に移植](https://zenn.dev/hazumu/articles/48cc409091d387) (Zenn)<br>
   開発者が共通の JSON テストと画面比較を先に整え、残りの画面は約3時間で完了、手直しは5カ所ほど

7. [Swift の探索処理、文字列の持ち方を変えるだけで時間を40%短縮](https://zenn.dev/iceman/articles/e4385f9f1bd5a1) (Zenn)<br>
   モンハンの装備検索アプリの作者が、独自の辞書型や InlineArray など4つの改善を効果の数値つきで紹介

8. [ping はもう setuid されていないし、raw socket も使ってない](https://zenn.dev/kariya_mitsuru/articles/7c3e9a51d0b264) (Zenn)<br>
   一般ユーザーでも動く理由を AlmaLinux と Ubuntu で追い、systemd の設定とカーネルの初期値に行き着く

9. [Claude Code の実験機能「advisor」、1月5日から標準でオフに](https://claude.com/changelog/claude-code-advisor-turns-off-by-default) (Anthropic・英語)<br>
    別モデルに助言を求める機能で、当面は環境変数で戻せるほか、サブエージェントでの代用も案内されている

10. [アポロ8号が撮った地球の写真に、中国の核実験の閃光　AI が58年後に発見](https://gigazine.net/news/20261227-apollo-8-nuclear-test/) (GIGAZINE)<br>
    Anthropic の研究者が画像カタログを Claude に探させ、専門家が1968年12月27日の水爆実験と日時・方向の一致を確認
