---
layout: post
title: "Ansible の公式配布サイトに侵入、Claude Desktop には隠れた端末チェック（ソフトウェアエンジニア）"
date: 2026-12-29
profile: engineer
tags: [AI, 開発, セキュリティ, 科学, ハードウェア]
serendipity: [11]
article_tags:
  - [セキュリティ, 開発]
  - [ハードウェア, 開発]
  - [セキュリティ, AI]
  - [AI, 開発]
  - [開発, AI]
  - [開発]
  - [開発]
  - [開発]
  - [開発]
  - [セキュリティ, 開発]
  - [科学]
---

構成管理ツール Ansible の公式配布サイト「Galaxy」が侵害され、調査のため停止中。Claude Desktop からは、利用者の端末を調べる隠し機能が見つかった。Raspberry Pi 5 で macOS 27 が仮想マシンなしで動き、Ruby 製アプリはスマホにも配れるようになった。

1. [Ansible の公式配布サイト「Galaxy」に侵入、ゼロデイを悪用](https://lava.security/blog/ansible-galaxy-compromise) (HN・英語)<br>
   発見したセキュリティ企業 Lava は、12月7日以降に Galaxy から取得したコレクションの改ざん確認を求めている

2. [Raspberry Pi 5 で macOS 27 が仮想マシンなしで動作](https://www.techno-edge.net/article/2026/12/28/6191.html) (はてブ)<br>
   有志の「Project Malum」と「Pectin」によるもので、Xcode や iPhone シミュレーターも動く

3. [Claude Desktop の隠れた端末チェック、自分の PC で動いたか調べるスクリプト](https://github.com/LayoutXML/Umber-Finch-check) (HN・英語)<br>
   対象は12月15〜28日に配布された版。Anthropic の技術者は不正アカウント対策の試験で停止済みと説明

4. [Claude Code に「同じ原因の不具合も直して」と足すと、24回中24回直った](https://qiita.com/itlicense/items/f51a39bc73c9944a57e4) (Qiita)<br>
   「直してください」だけでは6回どまりで、残る18回は直さずに返答で知らせるだけだった

5. [AI にコードを直接読ませず、解析ツールを書かせてレガシーを読み解く](https://www.infoq.com/articles/ai-legacy-system-discovery-ofbiz/) (InfoQ・英語)<br>
   業務システム Apache OFBiz を題材に、依存関係の洗い出しから最初の機能の切り出しまでを追う

6. [Python も Linux も Go のコードに変換する「wasm2go」、作者が狙いを語る](https://goccy54.hatenablog.com/entry/2026/12/28/153631) (はてブ)<br>
   goccy 氏が速度の低下を承知で WASM を挟むのは、変換したコードをサンドボックスに閉じ込めるため

7. [Ruby 製アプリをスマホにも配布できる「Outfit」1.0](https://kerrick.blog/articles/2026/outfit-portable-ruby-for-computers-smartphones/) (HN・英語)<br>
   アプリに同梱する Ruby 4.1.0 本体で、iPhone・Android に対応し、ネイティブ拡張を含む gem も使える

8. [画面を消すと音楽が止まる WebView アプリ、iOS と Android で原因は別](https://zenn.dev/herosoundiy/articles/96fcd2c266f74b) (Zenn)<br>
   iOS は回避策3つが行き止まりになり、再生を Swift 側へ移して解決。検証機は iOS 15.8 の iPad Air 2

9. [Xcode のキャッシュも消せる無料の Mac 掃除アプリ「PureMac」](https://github.com/momenbasel/PureMac) (GitHub Trending・英語)<br>
   MIT ライセンスで利用状況の送信もなし。CLI は --dry-run で削除対象を事前に確かめられる

10. [67行の HTML で作る「何も認証しないパスキー」](https://zenn.dev/ncdc/articles/ba2ef5c7d6edbf) (Zenn)<br>
   公開鍵をその場で捨てても、利用者には普通のログインに見える。サーバー側の検証が要る理由を実物で示す

11. [血液で測る「生物学的年齢」、採血の時間帯で7歳以上ずれることも](https://gigazine.net/news/20261228-biological-age-change/) (GIGAZINE)<br>
   ライス大学が過去7つの研究の血液データを分析。老化対策の効果を前後比較で測る研究にも関わる
