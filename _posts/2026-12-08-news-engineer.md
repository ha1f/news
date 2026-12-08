---
layout: post
title: "HashiCorp に供給網攻撃、Linux カーネルにポート乗っ取りの穴（ソフトウェアエンジニア）"
date: 2026-12-08
profile: engineer
tags: [AI, 開発, セキュリティ, ビジネス, 社会]
serendipity: [10, 11]
shared_with_main: {4: 9}
article_tags:
  - [開発, セキュリティ]
  - [セキュリティ]
  - [AI, ビジネス]
  - [AI]
  - [AI, 開発]
  - [AI, 開発]
  - [開発]
  - [開発]
  - [開発]
  - [AI]
  - [社会]
---

HashiCorp の bot アカウント3つが乗っ取られ、Vault や Terraform プロバイダのリリース署名鍵が抜かれた可能性。Linux カーネルにも一般ユーザーが TCP ポートを横取りできる穴が見つかり、週明けはサプライチェーンと足元の更新確認から。Apple の「エージェント向け App Store」構想や Cohere の音声認識モデルなど、AI を組み込む側の話題も続きます。

1. [HashiCorp の GitHub に供給網攻撃、リリース署名鍵が流出か](https://blog.flatt.tech/entry/hashicorp_repo_compromise) (はてブ)<br>
   GMO Flatt Security が13リポジトリへの攻撃の経路を整理し、lock ファイルや SHA での版固定を勧める

2. [Linux カーネルに、一般ユーザーが TCP ポートを乗っ取れる脆弱性](https://www.openwall.com/lists/oss-security/2026/12/07/3) (HN・英語)<br>
   CVE-2026-143532 として報告され、4.11 から 7.4-rc3 まで設定によらず影響を受ける

3. [Apple、AI エージェント向けの App Store を検討と報道](https://gigazine.net/news/20261207-apple-build-app-store-ai-agents/) (GIGAZINE)<br>
   Bloomberg のガーマン記者の報道で、iPhone 登場時の OS 選択になぞらえて Apple の狙いを読む

4. [Cohere、オープンな音声認識モデル「Transcribe 2」と端末向け Nano 版](https://techcrunch.com/2026/12/07/cohere-updates-its-open-source-transcription-model-launches-a-nano-version/) (TechCrunch・英語)<br>
   カナダの AI 企業による更新で、単語ごとのタイムスタンプと言語の自動判定が加わり、Nano 版は4.5億パラメータ

5. [逆伝播を手書きした小さなニューラルネットを、Rust で iPhone に載せる](https://zenn.dev/tamai_hideyuki/articles/rust-tiny-neural-net-on-iphone) (Zenn)<br>
   原付向けのオフライン音声ナビで「曲がり角まで何秒か」を走行記録から学習させ、距離÷速さと比べた

6. [サンゴ礁の保全現場で、コードを書いたことのない人がバイブコーディング](https://fig.blue/posts/they-are-vibecoding-in-the-field/) (HN・英語)<br>
   会議 Reef Futures で、電気も乏しい地域の保全活動家がサンゴの記録や募金サイトを AI で自作していた

7. [MySQL 8.4 に上げたら INSERT が25倍遅く、原因は change buffer の既定値](https://tech.every.tv/entry/2026/12/05/120000) (はてブ)<br>
   デリッシュキッチンの API で、レプリカ遅延から新規ユーザーのログインが週1回ほど失敗していた経緯

8. [Kubernetes で仮想マシンを動かす「KubeVirt」、CNCF の卒業プロジェクトに](https://www.publickey1.jp/blog/26/kuberneteskubevirtcncfgpu.html) (Publickey)<br>
   最新の 1.9 では GPU を DRA で割り当てる機能がベータになり、機密 VM の強化も続く

9. [JDK 28 がランプダウンの第1段階へ、JDK 29 の専門家グループも発足](https://www.infoq.com/news/2026/12/java-news-roundup-nov30-2026/) (InfoQ・英語)<br>
   Vector API が13回目のインキュベータとして JDK 28 に入り、JHipster や JBang の更新もまとめた週報

10. [OpenAI のパホツキ氏「AI 開発には止まる地点を決めるべき」](https://www.technologyreview.com/2026/12/07/1151253/openais-chief-scientist-we-must-establish-a-stopping-point/) (MIT TR・英語/一部会員限定)<br>
   取材の少ないチーフサイエンティストが、各社間の軍拡競争を最も恐れる理由と協調の案を語る

11. [カリフォルニア州、問い合わせで人間の担当者につなぐ権利を法制化](https://gigazine.net/news/20261207-california-right-to-human-customer-service/) (GIGAZINE)<br>
   2027年1月施行で、米国内の年間売上5億ドル超の企業に原則15分以内の人間対応を求める
