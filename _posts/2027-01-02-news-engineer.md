---
layout: post
title: "37signals が顧客情報流出の経緯を公開、Travis CI は6月末で終了（ソフトウェアエンジニア）"
date: 2027-01-02
profile: engineer
tags: [AI, 開発, セキュリティ, ハードウェア, 社会]
serendipity: [11]
article_tags:
  - [セキュリティ]
  - [開発]
  - [AI, 開発]
  - [AI, 開発]
  - [ハードウェア, 開発]
  - [開発]
  - [開発]
  - [開発]
  - [開発]
  - [開発]
  - [社会]
---

Basecamp の開発元 37signals で、顧客75,868アカウント分の情報が外部の人物に読まれた。原因は、1年以上前に自社の公開コードへ混ざった内部キー。老舗の Travis CI は6月末でオンライン版を終える。手元では、iOS 27 の端末内 AI や機械語の最適化を試した記録が年明け早々に並んだ。

1. [37signals、公開コードに残した内部キーから顧客情報が流出](https://37signals.com/notice/2026-12-30/post-mortem) (はてブ・英語)<br>
   氏名やメールなど75,868アカウント分。キーの違和感に気づきながら試さなかった経緯も書く

2. [Travis CI、オンライン版を2027年6月30日で終了へ](https://news.ycombinator.com/item?id=51150413) (HN・英語)<br>
   CI/CD サービスの老舗から届いた通知を利用者が投稿。終了日までは通常どおり動くという

3. [iOS 27 の端末内 AI に写真を選ばせたら、18回中5回しか当たらず](https://zenn.dev/kitasinkita/articles/0247d08a521daa) (Zenn)<br>
   先に物の名前を自由に書かせてから選ばせると18回とも正解に。試したのはシミュレータのみ

4. [AI に行列積の機械語を直接いじらせたら、最大3.4倍速に](https://qiita.com/Koukyosyumei/items/74a6b19e0e87fa54a268) (Qiita)<br>
   Codex が Clang の -O3 の出力を編集し、元の関数と同じ動きかどうかは Lean 4 で検証した

5. [CPU が命令を追い越して実行する様子を3Dで見る「OoOpsie」](https://ooopsie.dev/) (HN・英語)<br>
   1サイクルずつ進めながら、分岐予測の外れや Spectre で秘密が漏れる過程まで追えるシミュレーター

6. [Microsoft 元幹部「C# が Windows アプリ開発を衰退させた」](https://softantenna.com/blog/microsoft-exec-win32-csharp-windows-apps/) (はてブ)<br>
   Visual Basic などに携わった元ゼネラルマネージャーの持論で、Win32 に戻るべきだと説く

7. [コードを仕様の正とするなら、関数型ドメインモデリングを](https://zenn.dev/polyco/articles/cd1c9f6991aa7d) (Zenn)<br>
   約2年使ってきた開発者が、不正な状態を型で書けなくする設計と AI 駆動開発の相性を語る

8. [PostgreSQL の集計を本番 DB から切り離す「DBTrail」](https://www.infoq.com/news/2026/12/dbtrail-postgresql-analytics/) (InfoQ・英語)<br>
   数秒遅れの複製を Parquet に保ち、DuckDB で集計する OSS。既存のレポートツールからもつながる

9. [localhost には、設定なしで使えるサブドメインがある](https://charemza.name/blog/posts/development/tips/subdomains-of-localhost/) (HN・英語)<br>
   複数ドメインのアプリも /etc/hosts を触らず試せ、HTTPS なしでもブラウザが安全な接続と扱う

10. [Mac のコピー履歴をキーボードで呼び出す「Maccy」](https://github.com/p0deje/Maccy) (GitHub Trending・英語)<br>
   無料の OSS で macOS 14 以降に対応。名前をかたりマルウェアを配る偽サイトに開発元が注意を促す

11. [水切りの世界大会で、石をこっそり削った2選手が失格](https://gigazine.net/news/20270101-stone-skimming-cheating-scandal/) (GIGAZINE)<br>
   人口60人のスコットランドの島が舞台。ライバルたちは誰の仕業か知りつつ、名前を明かさなかった
