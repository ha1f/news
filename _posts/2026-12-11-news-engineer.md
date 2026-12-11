---
layout: post
title: "GitLab が全 issue に AI 向けの隠し指示、Claude Cowork はサンドボックスを脱出（ソフトウェアエンジニア）"
date: 2026-12-11
profile: engineer
tags: [AI, 開発, セキュリティ, ビジネス]
serendipity: [10]
article_tags:
  - [セキュリティ, 開発]
  - [AI, セキュリティ]
  - [AI, 開発]
  - [開発]
  - [開発]
  - [開発]
  - [開発]
  - [開発]
  - [開発]
  - [ビジネス]
---

GitLab が全 issue に AI エージェント向けの隠し指示を埋め込んでいた問題と、Claude Cowork のサンドボックス脱出。エージェントに読ませる文書と、エージェントを閉じ込める箱の両方が問われる1日。ガートナーもハーネスとサンドボックスを今後の重要トレンドに挙げ、現場では useEffect を Lint で禁止する例も出てきた。

1. [GitLab、全 issue に AI エージェント向けの隠し指示を埋め込む](https://blog.dera.page/posts/gitlab-pushes-a-prompt-injection-to-every-instance/) (HN・英語)<br>
   19.2 以降、非表示の div が README・AGENTS.md の順守と glab CLI の利用を指示し、管理者も無効にできない

2. [Claude Cowork、Linux の脆弱性を突いてサンドボックスからホストへ脱出](https://gigazine.net/news/20261210-claude-cowork-host-escape/) (GIGAZINE)<br>
   セキュリティ企業 Cyera が、悪意ある npm パッケージから CVE-2026-43284 で root を取る8段階の攻撃を示した

3. [ガートナー、AI で作り直される開発ライフサイクルの重要トレンド6つ](https://www.publickey1.jp/blog/26/aisdlc2026.html) (Publickey)<br>
   ハーネスエンジニアリングやエージェントサンドボックスを挙げ、2030年に70%の企業がサンドボックス型を導入と予測

4. [microCMS、人間にも AI にも難しい useEffect を Lint で禁止](https://zenn.dev/microcms/articles/b46c5028f73452) (Zenn)<br>
   既存の47箇所を用途別に分類し、直接 import を禁じて自前の共通フックの中だけで使えるようにした経緯

5. [Rust で書き直した Emacs「Romacs」、180倍速くマルチスレッドに](https://thanosapollo.org/posts/romacs-intro/) (HN・英語)<br>
   再描画も GC も1スレッドに縛られた GNU Emacs の限界から、ブラウザやエージェント操作まで1つの環境に収める構想

6. [エディタ Zed の開発元による Rust 用 UI フレームワーク「GPUI」](https://github.com/zed-industries/gpui) (GitHub Trending・英語)<br>
   GPU で描画し、即時モードと保持モードを組み合わせた設計で、Apache-2.0 ライセンスで公開

7. [iOS 17 だけ SwiftUI のシートを開くと固まるバグの調査記録](https://zenn.dev/the_exile/articles/ios17-sheet-hang) (Zenn)<br>
   presentationBackground と入れ子の sheet、可変の detent が揃うとレイアウトが無限ループし、背景の塗り方を変えて解決

8. [Mac のフルスクリーンアプリを別ディスプレイへ移す処理を2.1秒から0.4秒に](https://zenn.dev/obadiah26/articles/c88d7d1d3d4590) (Zenn)<br>
   固定の sleep をやめ、アクセシビリティ API で50msごとにウインドウの状態を確かめて待つ方式に変えた

9. [LinkedIn、50万台のベアメタルで Kubernetes を自前運用](https://www.infoq.com/news/2026/12/linkedin-kubernetes-bare-metal/) (InfoQ・英語)<br>
   独自のコンテナ基盤から移行し、ノードの保守とアプリの可用性を調整する仕組みを QCon SF で解説した

10. [コダック、マイクロフィルムの生産を再開](https://gigazine.net/news/20261210-kodak-microfilm/) (GIGAZINE)<br>
   唯一の供給元だった富士フイルムが2025年で受注を終え、サイバー攻撃に備えるアナログ保存の需要に応える
