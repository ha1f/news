---
layout: post
title: "AWS がオープンモデル「Ergo」公開、ty は 1.0 に（ソフトウェアエンジニア）"
date: 2026-12-02
profile: engineer
tags: [AI, 開発]
serendipity: [11]
shared_with_main: {1: 3}
article_tags:
  - [AI]
  - [AI, 開発]
  - [AI, 開発]
  - [開発]
  - [AI, 開発]
  - [AI, 開発]
  - [開発]
  - [AI, 開発]
  - [開発]
  - [開発]
  - [開発]
---

AWS が re:Invent 2026 で自社開発のオープンウェイトモデル「Amazon Ergo」を公開し、Lean でバグを論理的に洗い出す「Project C2」も発表。Astral の型チェッカー ty は 1.0 に到達した。エージェントに書かせたコードを、どこまで速く安く、そしてどこまで確かに回せるか。そんな問いが並ぶ1日。

1. [AWS、自社開発のオープンウェイトモデル「Amazon Ergo」を公開](https://www.publickey1.jp/blog/26/awsamazon_ergoai.html) (Publickey)<br>
   Hugging Face で無料配布。Bedrock では毎秒400トークン、入力100万トークン1ドルをうたう

2. [Claude の5分キャッシュ、休憩のたびに請求の15%が消える](https://www.requesty.ai/blog/claude-5-minute-prompt-cache) (HN・英語)<br>
   API ゲートウェイの Requesty が30日分を集計。5〜30分の中断で失う割合は、30分 TTL の GPT だと0.8%

3. [AWS「Project C2」、AI が Lean で仕様を書いてバグを探す](https://www.publickey1.jp/blog/26/awsproject_c2ailean.html) (Publickey)<br>
   分散トランザクションやマルチスレッドなど、実行順序が爆発するコードを有界モデル検査で確かめる

4. [Astral の Python 型チェッカー「ty」が 1.0 に](https://astral.sh/blog/ty-1.0) (HN・英語)<br>
   uv・Ruff を作った Astral の Rust 製ツール。OpenAI 社内では移行で中央値24倍速、ピークメモリ73%減

5. [エージェントが書いた PR 説明を清書する専用エディタ「Draftmux」](https://draftmux.raine.dev/) (HN・英語)<br>
   Claude Code や pi から下書きを渡し、GitHub や Slack での見え方をプレビューしながら直して戻せる

6. [Microsoft Foundry、本番エージェントを改善し続ける最適化ループ](https://www.infoq.com/news/2026/11/foundry-agent-optimizer-loop/) (InfoQ・英語)<br>
   本番トレースを材料に指示やスキルの変更候補を順位付けする仕組みで、オプティマイザ本体はまだプレビュー段階

7. [ソフトウェアファクトリーにも「セカンドシステム症候群」](https://blog.nishimu.land/entry/2026/11/28/140708) (はてブ)<br>
   1969年の日立のソフトウェア工場まで遡り、工場づくりが目的化して SDLC の改善が置き去りになる懸念を論じる

8. [コーディングエージェントに図を描かせるスキル集「diagram-design」](https://github.com/cathrynlavery/diagram-design) (GitHub Trending・英語)<br>
   Claude Code や Cursor などで52種類の図を、Mermaid を使わず単体の HTML + SVG として書き出させる

9. [iOS ウィジェットの設置状況を、アプリ本体から計測する](https://zenn.dev/reality_tech/articles/48a97d890bbcb1) (Zenn)<br>
   REALITY の事例。約30MBのメモリ上限を避け、本体側の WidgetCenter で種類とサイズを記録する

10. [Swift アプリの保存形式に Protobuf、nanopb なら軽く組める](https://qiita.com/umireon/items/a0442bbc15e9986844e0) (Qiita)<br>
   Apple の swift-protobuf はビルド中に protoc まで作って重い。nanopb は約4,600行の C 実装で SwiftPM に対応

11. [完璧なレトロゲームエミュレーターが作れない理由](https://tech.iimon.co.jp/entry/2026/12/01) (はてブ)<br>
   スーファミのエミュレーターで作った TAS の入力が、実機では少しずつずれていく原因をタイミングから追う
