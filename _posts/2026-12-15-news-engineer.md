---
layout: post
title: "OpenAI・Google・DeepSeek がエージェント機能を相次ぎ投入（ソフトウェアエンジニア）"
date: 2026-12-15
profile: engineer
tags: [AI, 開発, セキュリティ, 科学]
serendipity: [11]
article_tags:
  - [AI]
  - [AI]
  - [AI]
  - [セキュリティ, AI]
  - [セキュリティ, 開発]
  - [開発, AI]
  - [開発]
  - [開発]
  - [開発]
  - [開発]
  - [科学]
---

OpenAI が声で Mac を操る「Skydive」を出し、Google は「Gemini agent」、DeepSeek もコンピュータ操作を強めた新版を投入。エージェントの手が届く範囲が一気に広がる一方で、その設定ファイルを狙う攻撃や、週末の CI が積み上げた LLM の請求書も届いた。

1. [OpenAI、声で Mac を操作する「Skydive」を公開](https://techcrunch.com/2026/12/14/openais-skydive-offers-high-speed-voice-controlled-computer-use/) (TechCrunch・英語)<br>
   ChatGPT のデスクトップアプリに入る機能で、既存の音声機能より17倍速いと OpenAI は説明する

2. [Google、Gmail や予定表とつながる「Gemini agent」を投入](https://techcrunch.com/2026/12/14/googles-new-gemini-agent-takes-on-muse-and-instinct/) (TechCrunch・英語)<br>
   新設の Agent タブから店への在庫の電話確認や UCP 経由の注文までこなし、まず米加豪韓で提供

3. [DeepSeek、V4.1 Flash を更新しエージェント能力を強化](https://api-docs.deepseek.com/zh-cn/updates/) (HN・中国語)<br>
   Terminal Bench 4.1 で61.1を記録、API の呼び方と価格は据え置きで deepseek-flash のまま使える

4. [AI コーディングツールの設定ファイルを狙う攻撃「AI Hulud」](https://gigazine.net/news/20261214-ai-hulud/) (GIGAZINE)<br>
   2025年の Shai-Hulud の派生型で、感染経路をパッケージからエージェントが読む設定ファイルに移した

5. [AI に AWS CLI を任せるとき、readonly プロファイルの制限だけでは防げない](https://zenn.dev/genda_jp/articles/62d965b8a9fc1c) (Zenn)<br>
   GENDA の検証で、同じ sso_session のプロファイル同士だとログインの指定が権限の歯止めにならないと判明

6. [週末に CI が LLM を呼び続け、月曜に15万円の請求](https://zenn.dev/timetree/articles/ci-llm-cost-weekend-loop) (Zenn)<br>
   TimeTree で Renovate の脆弱性対応 PR 2本の CI が約25時間に1,586回走り、Vertex AI を叩き続けた

7. [Lyft、偽の決済代行を作って決済サービスも本番負荷試験に](https://www.infoq.com/news/2026/12/lyft-fake-payment-provider/) (InfoQ・英語)<br>
   決済代行側の失敗や再試行を偽の実装で再現し、実際のお金を動かさずに規模と新しい流れを確かめる

8. [iOS と Android のアプリをブラウザでも動かすシミュレータ「Peach」](https://peachsim.com/why) (HN・英語)<br>
   UIKit や SwiftUI など139のフレームワークを Swift で作り直し、UI テストは iOS Simulator の7倍速い

9. [サイトに「インストール」ボタンを置ける Web Install API、Chrome と Edge で利用可能に](https://www.publickey1.jp/blog/26/webweb_install_apichromeedge.html) (Publickey)<br>
   OS ごとにばらばらだった PWA の導入手順をそろえ、ストア型のサイトから他のアプリも入れられる

10. [5万行を約48ミリ秒でビルドする小さなシステム言語「Pomar」](https://bbodi.github.io/pomarlang/) (HN・英語)<br>
   変更や確保、所有権の受け渡しを呼び出し箇所の印で示し、LLVM を使わず C99 の単一バイナリで動く

11. [南極の氷が解け、西南極の大地が年に最大5cm隆起する理由](https://gigazine.net/news/20261214-antarctica-melting-ice/) (GIGAZINE)<br>
   コロラド大学ボルダー校などが地球内部の3Dモデルで、数千年かかるはずの隆起が数十年で進む仕組みを探った
