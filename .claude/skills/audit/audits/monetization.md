# 収益化準備監査

- **監査ID**: monetization
- **目的**: 収益化（課金・広告いずれの形でも）の前に満たすべき法令・規約・表示の要件を棚卸しし、人間の判断が要る点を「整理された論点」の状態にしておく
- **対象**: references/sources/ の各ソース利用条件、サイトの表示（規約・プライバシーポリシー・運営者情報）、課金・広告・解析の導入計画（VISION.md の M5、docs/m5-paid-delivery.md）

GUARDRAILS は「ソースの利用規約の整理は収益化前に人間が行う」と定める。この監査はその人間の判断を代行せず、判断に必要な材料（各ソースの条件・法令の要件・選択肢）を再現可能に揃える下準備を担う。

## 再監査トリガー

- M5（収益化）の着手前 — 必須
- ニュースソースの追加時（追加分の商用利用条件の確認）
- 広告・アクセス解析・課金手段を導入する PR
- 有料配信の実装 PR（#528 とその後続。設計 docs/m5-paid-delivery.md との整合と、下の「有料配信（メール）導入時の要件」）
- ソース利用条件の棚卸し（[data/monetization-sources.md](data/monetization-sources.md) 冒頭の確認日）から6ヶ月以上経過（ソースの規約は変わる。有料配信 PR の差分監査の履歴行では、この確認日は更新しない）

## チェックリスト

法令は e-Gov 法令検索（https://laws.e-gov.go.jp/）と消費者庁・総務省の公表資料、ソース条件は各ソースの規約ページを一次情報とする。

### ソース利用条件の棚卸し

- [ ] 全ソース（references/sources/*.md）について、RSS/API の利用規約・商用利用の可否・帰属表示要件を一次情報で確認し、各ソース定義の「利用条件」セクションと [data/monetization-sources.md](data/monetization-sources.md) の詳細（引用・横断整理）を更新する（前回確認日からの差分を見る）
- [ ] AI での処理に対する制限（生成 AI/RAG 利用の除外条項、robots.txt の AI クローラ拒否・Content-Signal）の有無を確認する。明示的に AI 利用を制限するソースは除外を提案する（オーナー方針 #241: AI 不可のソースは使わない。非営利の現状にも効く）
- [ ] 商用利用不可・要許諾のソースを特定し、収益化時の扱いの選択肢（除外・許諾申請・代替ソース）を整理する
- [ ] サードパーティ経由のソース（GitHubTrendingRSS 等）は、経由サービスと元サービスの両方の条件を確認する

### 課金導入時の要件

- [ ] 特定商取引法に基づく表記の要件（事業者名・所在地・連絡先・対価・支払時期・解約条件）を整理し、開示範囲の論点を人間に渡せる形にする
- [ ] 決済プロバイダの利用規約・禁止コンテンツ規定と本サービスの適合を確認する（契約自体は人間）
- [ ] 有料化の範囲と著作権法47条の5への依拠の関係を確認する（legal 監査と併走）
- [ ] 申込画面（配信サービス等の委託先の画面を含む）に、役務の分量（配信頻度・期間）と特商法11条1〜5号の事項（1号 対価・2号 支払時期と方法・3号 提供時期・4号 申込期間の定め・5号 解除に関する事項）と、定期課金なら分量として期間・自動更新の旨・各回と総額が表示され、解約がオンラインで完結するか（特商法12条の6＋消費者庁 通信販売広告Q&A Q21）。サービス選定の必須要件として確認する
- [ ] ポイント・前払い商品を発行せず、対価は決済プロバイダ経由の都度・定期課金に限る前提が維持されているか（資金決済法の登録不要の整理）
- [ ] 価格ページ・申込導線の訴求文（無料期間→有償移行の時期と金額、「公開サイトと重複しない」等の提供内容の説明）が実装と一致しているか（景表法 優良誤認・有利誤認）。課税事業者なら税込の総額表示（消費税法63条）
- [ ] LLM 提供者の規約で、出力の商用利用・サービスの再販禁止の範囲と本サービスの提供形態（読者ごとのキュレーション出力の販売）の関係を確認する（契約の確認は人間）

### 有料配信（メール）導入時の要件

- [ ] 配信サービスの利用規約（禁止コンテンツ・知的財産条項・準拠法）と本サービスの適合を確認し、受信者ごと（またはタグごと）に別の本文を API で送れることを公式ドキュメントで確認する（契約・アカウント開設は人間）
- [ ] 本番に使う送信経路で、テンプレート変数と配信停止リンクが機能し、件名・本文にテスト表示が付かないことを公式ドキュメントで確認する。下書きの試送などプレビュー用の経路は、配信サービスによって件名にテスト表示が付き配信停止リンクが機能しないので、API 上 1 人に送れることだけでは本番の経路にならない（2026-11-01 の履歴）
- [ ] 読者ごとの個人データの所在を棚卸しする: 配信サービス上のメールアドレス、private repo 上の読者ID・購読者ID・関心分野（プロファイル）は照合可能な個人情報データベース等に当たりうる。privacy.md の収集情報・委託先・開示等請求の記述と一致しているか（legal 監査と併走。文面は保護パス）
- [ ] 配信サービスが外国にある場合、個人情報保護法28条の要件（本人同意＋当該外国の制度等の情報提供、または基準適合体制）を申込導線と privacy.md で満たす設計か
- [ ] 配信メールに送信者の氏名又は名称と受信拒否の通知先が表示されるか（特定電子メール法4条。施行規則9条の受信拒否ができる旨・住所・苦情問合せの受付先と、規則7条の表示位置〔受信拒否ができる旨は通知先の直前又は直後〕を含む）。表示事項はメールの中身で変わる: 広告が付随的なだけのメール（規則6条）は4条2号と規則9条の事項が外れて名称だけで足り、お知らせ・プラン案内の同送が広告宣伝そのものに当たるなら全事項と3条のオプトイン・配信停止の導線が要る
- [ ] 有料 run で使うソースが、ソース定義の「商用利用（課金）」の値（`可` のみ。許諾取得後の値は STYLEGUIDE.md に未定義で、使うなら語彙の追加が要る）で機械的に絞られているか。無料テスト配信は非商用の範囲に留まるか

### 広告導入時の要件

- [ ] 景品表示法・ステルスマーケティング規制: 広告と編集コンテンツの区別表示の要件
- [ ] 広告と記事選定の独立性の方針整理（方針決定は GUARDRAILS が人間に留保。論点整理まで）

### 解析導入時の要件

- [ ] 外部送信規律（電気通信事業法）の公表事項の整理
- [ ] プライバシーポリシーの更新要否（legal 監査と併走）

## 人間に残す判断

- 収益化の形の決定と着手判断（VISION.md のフェーズ・マイルストーン判断）
- 決済プロバイダとの契約
- 商用利用不可ソースの除外・許諾申請の判断
- 事業者情報（氏名・住所等）の開示範囲
- 配信サービスの選定と契約（越境移転の整理を含む）、配信メールの送信者表示

## 監査履歴

| 日付 | 対象 | 結果 | 成果物 |
|---|---|---|---|
| 2026-08-28 | `3db0218` | 22ソースの利用条件と収益化法令要件を棚卸し。商用明示許可のソースは無く、収益化前に除外・許諾照会の判断が必要。非営利の現状にも要判断論点あり（AI 利用条項・改変禁止・日経非公式フィード）→ [#241](https://github.com/ha1f/news/issues/241)（hold）で人間に委任 | [data/monetization-sources.md](data/monetization-sources.md) |
| 2026-10-11 | `dfe92d8`（PR #527 docs/m5-paid-delivery.md の M5 設計の差分監査。専門家の助言ではない） | 設計は #241 を本番課金のゲートとして正しく扱い、商用明示許可ソース 0 の前回総括は新設計を拘束する（18 ソース中 不可 5・要許諾 4・要連絡 1・要判断 3・規定なし 5）。Stripe 3.6%+0.7%・Buttondown 100 人無料+$9 は一次情報で一致、Substack 10% は今回も公式ページを取得不可。要修正 4 件を設計 doc に反映: 有料 run のソース絞り込み手段、特商法表記は「要否」でなく運営者の義務、申込画面の 12 条の 6 表示と解約導線を選定要件に、privacy.md の矛盾 2 文と委託先・開示請求。要判断の新規 2 件（外国の配信サービスへの個人データ提供〔個情法 28 条〕、LLM 規約の再販禁止との関係）と、既出の論点 4〜6 が着手時期に入った旨を #241 に通知。チェックリストに「有料配信（メール）導入時の要件」と課金 4 項目を追加 | 週次 audit の PR（本履歴と設計 doc 修正を同梱）・[#241 コメント](https://github.com/ha1f/news/issues/241) |
| 2026-10-18 | `4a79c69`（PR #541 `render_email_body.py`・PR #556 `send_email.py` の有料配信の実装 PR の差分監査。チェックリスト「有料配信（メール）導入時の要件」5 項目と課金 2 項目を見た。専門家の助言ではない） | 要修正 1 件: `send_email.py` の 1 人への送信経路（`status: transactional` で作成 → `/v1/subscribers/{id}/emails/{email_id}`）が一次情報で裏取りできず（公式 OpenAPI の EmailStatus は observability 用、API changelog 2025-04-17 は transactional を workflow/automation 送信の表示値と説明、同 endpoint は finalized 専用で draft は 2024-06-27 から拒否）、公式仕様にある `status: draft` + `POST /v1/emails/{id}/send-draft`（`subscribers` に購読者 ID）へ差し替え（テスト 13 件 OK）。本文の中身（見出し・リード・原文リンクのみ、記事本文・画像なし）とメールアドレス非保持（購読者 ID のみ受理、ログは gitignore の output/ 下）は設計どおりで適合。要判断 2 件（新規）: 配信メールの送信者表示と受信拒否窓口（特定電子メール法 4 条）のフッタが本文にも Buttondown 側の自動付与の記載にも無い（文面はオーナー）、Buttondown の規約・DPA（準拠法 Delaware、処理地 米国、サブプロセッサ 11 社: AWS・Mailgun・Postmark・Stripe 等、DPA 2026-09-17 更新）を個情法 28 条の材料として #241 論点に追加。有料 run のソース絞り込みは日次手順が未実装で対象外。ソース定義は前回から変更なし | 週次 audit の PR（本履歴・`send_email.py` 修正・設計 doc の反映を同梱） |
| 2026-10-25 | `1257672`（PR #577 `fetch_feeds.py --paid`・#583 `paid_daily.py` と日次手順・#590 `send_email.py` の draft + send-draft 経路・#593 費用実測、の有料配信 PR の差分監査。チェックリスト「有料配信（メール）導入時の要件」5 項目と課金 2 項目（特商法表記・LLM 規約）を見た。専門家の助言ではない） | 要修正 1 件: 設計 doc の「人間にしかできない判断・作業」に LLM 契約の確認が無かった（#241 10/11 新規論点 2 の反映漏れ。#593 が定額プラン前提の費用を載せたので、当たる契約が論点になる）→ 項目 10 を追記。Consumer Terms（発効 2025-10-08）は商用利用を禁じないが「resell the Services」を禁止、Commercial Terms（発効 2025-06-17）は顧客向け製品への利用を明示許可（いずれも 2026-10-25 に公式ページで確認）。適合: `--paid` は 18 ソース全部を除外して exit 3（実測 `--paid --list`。可 0・不可 5・要許諾 4・要連絡 1・要判断 3・規定なし 5。ソース定義の商用利用の値は前回から無変更）、`paid_daily.py` はメールアドレスを受け付けず、読者 ID・購読者 ID・プロファイルは private repo 側、公開 repo に書けるのは件数と成否の書式だけ、`send_email.py` の send-draft（`SendDraftInput.subscribers`、"Send a draft email to specific recipients"）は公式 OpenAPI（docs.buttondown.com/openapi.json、2026-10-25 取得）と一致。要判断（継続）: 特電法 4 条のフッタは evaluate が #595 を起票済み（重複起票せず）、privacy.md の 2 文と個情法 28 条は未改訂（#241）、send-draft が本番配信に使えるか（下書き表示・配信停止リンク）は OpenAPI にも記載が無く未確認のまま。補強の提案（issue 化せず）: `finalize` は本文の出典ラベルが「可」のソースかを見ていない（絞り込みは取得段階だけ）。unittest 7 置き場 全件 OK | 週次 audit の PR（本履歴と設計 doc 修正を同梱）・[#241 コメント](https://github.com/ha1f/news/issues/241) |
| 2026-11-01 | `ef11a1e`（PR #598 `render_email_body.py --footer`・`paid_daily.py`・`send_email.py` のフッタと送信止め、PR #602 docs/m5-paid-delivery.md の費用実測、の差分監査。チェックリスト「有料配信（メール）導入時の要件」の特電法 4 条の項目を一次情報（e-Gov 法令検索の法 2〜4 条・施行規則 5〜9 条、docs.buttondown.com の sending-emails・template-variables・openapi.json）で見直し、他 4 項目と課金の LLM 規約の項目は前回からの差分で見た。専門家の助言ではない） | 要修正 3 件（いずれも設計 doc）: (1) 「Buttondown の docs に配信停止リンクが自動で付く旨の記載が無い」（10/18 以来の記述）は誤りで、Sending emails に「automatically appends an unsubscribe link to all emails」とある → 自前フッタを入れる理由を 4 条 1 号の名称・規則 9 条の住所と問合せ先・規則 7 条 1 項 2 号の表示位置に書き換え、(2) 同じページが下書きの試送は件名に `[PREVIEW]`、本文の配信停止リンクは「renders in drafts but won't function until the email is sent」と明記 → send-draft 経路が本番に使えない公算を書き、OpenAPI にある `filters`＋`publish` の経路（#615 が共有フィードで実装中。1 人宛は読者ごとのタグが要る）を代替として記載、(3) `lines` を「任意」から規則 9 条 2・3 号の住所・受付先（メール外に置くならその場所を示す情報）に。適合: #598 の本文は名称（4 条 1 号）、受信拒否ができる旨が通知先の直前（規則 7 条 1 項 2 号）、HTML とテキストの両方に表示（テストのサンプル 1 件で描画を確認）、文面は private repo 側、未設定なら `finalize --send` と `send_email.py --send` の両方が止まる（unittest 7 置き場 全件 OK）。#602 は費用の実測値のみで、LLM 契約の論点（#241 10/25）に変化なし。要判断: 有料の内容メールが特定電子メールに当たるか（当たらない／付随的な広告のみ〔規則 6 条 3 号、名称だけ〕／広告を含む〔全事項〕）と送信経路の切り替え → #241 にコメント。チェックリストに「テスト用と本番の送信経路の区別」と規則 9 条・7 条の事項を追記 | 週次 audit の PR（本履歴と設計 doc 修正を同梱）・[#241 コメント](https://github.com/ha1f/news/issues/241#issuecomment-6552276087) |
| 2026-11-22 | `db27b91`（PR #648 `paid_daily.py --feed`・`send_email.py --tag-id` のプレミアムフィード一斉配信（`filters`＋`publish`）、PR #681 完全パーソナライズの送信経路を send-draft から読者専用タグで絞った `publish` に変更、PR #668/#669/#672/#676 の費用実測、の差分監査。チェックリスト「有料配信（メール）導入時の要件」6 項目と課金の LLM 規約の項目を見た。一次情報は docs.buttondown.com の openapi.json（2026-11-22 取得、paths 77）と sending-emails・api-emails-publish。11/01 の履歴行と定義の改訂は PR #656 から 394a87e（11/22）で main に取り込み済み。専門家の助言ではない） | 要修正 1 件（設計 doc）: 完全パーソナライズが送る前に引く `GET /v1/subscribers?tag=<読者専用タグ ID>` は、OpenAPI の `tag` パラメータが「with the given tag(s)」とだけ書き ID か名前かを明記しない（`Subscriber.tags` は名前の配列、`EmailFilter` だけが「Tag filters require the tag's ID」）。ID で引けない形だと `count` が 1 にならず送らずに止まる（届かない側に外れ、誤配には倒れない）ので、初回実送信の確認項目に追記。適合: タグで絞った配信は `EmailInput.filters`（`EmailFilterGroup`、field `subscriber.tags`・operator `contains`〔Operator enum に有〕・値はタグ ID）と `POST /v1/emails/{id}/publish`（"Publish an email"、本文は `EmailUpdateInput`）で公式 OpenAPI と一致、`status: draft` で作って応答の status と filters の一致を確かめてから publish、`archival_mode: disabled`（ArchivalMode enum に有）でアーカイブ非公開。#681 で send-draft（docs: 件名に `[PREVIEW]`、配信停止リンクは送信まで機能しない）を外したので、11/01 の論点 1（本番経路）は解消し、特電法 4 条のフッタ（#598）の `{{ unsubscribe_url }}` は publish 経路で機能する前提に乗った（Buttondown 自身の自動付与と二重になる点は初回実送信で見る）。読者専用タグは読者どうし・フィードのタグと重ねない検査、送る前に持つ人が 1 人かの確認、メールアドレス非保持、ログは gitignore の output/ 下、readers.json に増えた `tag_id` は配信サービス側の識別子で privacy.md の整理（#241 論点、設計 doc 項目 6）の範囲を超えない。`fetch_feeds.py --paid --list` は実測で 18 ソース全部を除外（可 0・不可 5・要許諾 4・要連絡 1・要判断 3・規定なし 5。10/25 と同じ）で有料 run は 1 件も作れず、実購読者も無いので個情法 28 条・privacy.md の 2 文は着手前の継続論点のまま。費用実測の 4 PR は LLM 契約の論点（#241 10/25）に変化なし。unittest: test_send_email 19・test_paid_daily 37・test_render_email_body 20・test_commercial_filter 8 全件 OK。継続提案（issue 化せず）: `finalize` は本文の出典ラベルが「可」のソースかを見ていない（10/25 と同じ） | 週次 audit の PR（本履歴と設計 doc の追記を同梱） |
| 2026-11-29 | `f9d9585`（PR #705 `paid_daily.py`・`render_email_body.py` の件名と先頭見出し「{フィード名}｜{1本目の見出し}ほかN本（M/D）」、PR #706 `render_email_body.py` のセレンディピティ枠の印、PR #698 `paid_daily.py` の話題照合の窓（コメントの数字だけ。`RESTORE_DAYS` は 14 のまま）、の差分監査。チェックリスト「有料配信（メール）導入時の要件」6 項目と課金の LLM 規約の項目を見た。一次情報は docs.buttondown.com の openapi.json（2026-11-29 取得、paths 77）と sending-emails。terms/privacy/about・`send_email.py`・`fetch_feeds.py`・ソース定義は db27b91 から無変更。専門家の助言ではない） | 要修正なし。適合: 件名は `EmailInput.subject`（必須、maxLength 2000）に `send_email.py` が HTML の `<title>` を unescape して渡し、長さはフィード名 30 字＋見出し 40 字＋本数・日付で上限に遠い。`[PREVIEW]` が付くのは docs 上 send draft だけで、publish 経路（#681）は変わらず。フィード名は private repo のプロファイルの front matter `title` から取り、公開 repo に書ける文の書式（`SUMMARY_RE`）と警告文は reader_id だけで、件名・見出しは公開側に出ない。セレンディピティ枠の印「興味の外から、視野を広げる1本」は `_layouts/post.html` と同文の編集上の表示で広告・宣伝の文言ではなく、特電法 4 条の分類（11/01 の要判断）を動かさない。フッタ（#598）は無変更。`fetch_feeds.py --paid --list` は実測で 18 ソース全部を除外（可 0・不可 5・要許諾 4・要連絡 1・要判断 3・規定なし 5。11/22 と同じ）。費用実測の PR は無く LLM 契約の論点（#241 10/25）に変化なし。unittest: test_paid_daily 41・test_render_email_body 33・test_send_email 19・test_commercial_filter 8・test_email_preview 10 全件 OK。要判断（継続）: privacy.md の 2 文・個情法 28 条・特電法の分類は着手前のまま（#241）。要判断（legal 論点 3 拡張の範囲。新規起票せず）: 件名と先頭見出しに 1 本目の自作見出しが出典表示なしで出る（本文の各項目には出典ラベルが付く。公開側の `<title>`/OGP と同じ性質）。継続提案（issue 化せず）: `finalize` は本文の出典ラベルが「可」のソースかを見ていない（10/25・11/22 と同じ） | PR #719（本履歴） |
| 2026-12-06 | `a4b01d7`（PR #723 `render_email_body.py` の HTML 版にラベルと遷移先が違う項目だけ遷移先ドメインを出す、の差分監査。チェックリスト「有料配信（メール）導入時の要件」の本文の中身・個人データの所在・特電法の分類と、課金の LLM 規約の項目を差分で見た。`send_email.py`・`paid_daily.py`・`fetch_feeds.py`・ソース定義・docs/m5-paid-delivery.md・privacy.md は f9d9585 から無変更で、送信経路に触れていないため Buttondown の一次情報は再取得していない。専門家の助言ではない） | 要修正なし。適合: 遷移先ドメインは `check_link_domains.label_matches` と公開 repo の `_data/source_domains.json`（ソース定義から生成）で判定し、サイトの日次ページ（#183・#564）と同じ帰属の補強。本文に外部画像・追跡用の読み込みは無く（`render_email_body.py` に `<img>`・外部 URL の埋め込みなし）、取得・保持する個人データは増えない。テキスト版は不変で、表を読めないときは警告して遷移先を出さずに本文を作る。「↗ ドメイン」は編集上の表示で広告・宣伝の文言ではなく、特電法 4 条の分類（11/01 の要判断）を動かさない。フッタ（#598）・publish 経路（#681）は無変更。`fetch_feeds.py --paid --list` は実測で 18 ソース全部を除外して exit 3（可 0・不可 5・要許諾 4・要連絡 1・要判断 3・規定なし 5。11/29 と同じ）。LLM 契約の論点（#241 10/25）に変化なし。unittest: test_render_email_body 38・test_paid_daily 41・test_send_email 19・test_commercial_filter 8・test_email_preview 10 全件 OK。要判断（継続）: privacy.md の 2 文・個情法 28 条・特電法の分類は着手前のまま（#241）。継続提案（issue 化せず）: `finalize` は本文の出典ラベルが「可」のソースかを見ていない（10/25 以来） | PR #743（本履歴） |
| 2026-12-27 | `0b340bd`（PR #754 Anthropic ソース追加〔claude.dev `rss.xml`・claude.com `/changelog/rss.xml`。12/20 マージで、12/20 の監査対象 `11de8dc` の後〕の差分監査。再監査トリガー「ニュースソースの追加時」。チェックリスト「ソース利用条件の棚卸し」4 項目を見た。一次情報は claude.dev Terms of Use（Last updated 2026-09-18）・Anthropic Consumer Terms（Effective 2025-10-08。claude.com のフッタから参照）・両サイトの robots.txt と応答ヘッダ（いずれも 2026-12-27 取得）。有料配信の実装・docs/m5-paid-delivery.md・privacy.md は a4b01d7 から無変更。専門家の助言ではない） | 要修正なし。適合: anthropic.md の「利用条件」（AI利用 可 / 商用利用（課金） 要判断 / 広告 要判断 / 義務 出典明示 / 制約 推薦の示唆禁止・商標）は規約の文言と一致（claude.dev §2「read, share links to, and quote brief excerpts of it with attribution」、複製・再公開・販売は書面許可、§3 商標、§4 endorsement の示唆禁止。Consumer Terms §3 は AI の開発・学習と競合サービス、明示の許可の無い自動アクセス・クロールを禁じ、要約への規定は無い。生成 AI/RAG の除外条項・Content-Signal は両サイトとも無し。robots.txt は両サイト `User-Agent: *` / `Allow: /`）。サードパーティ経由でない一次ソース。`fetch_feeds.py --paid --list` は実測で 19 ソース全部を除外（可 0・不可 5・要許諾 4・要連絡 1・要判断 4〔Anthropic で +1〕・規定なし 5）。取得 UA は `fetch_article_context.py` の `USER_AGENT`（`ha1f-news/1.0` と連絡先 URL。10/25 の要判断の方向）。12/21〜12/27 の投稿で Anthropic 由来は 5 本（`_posts/` の 35 ファイル〔main＋ペルソナ 4〕を grep、全部 changelog、ユニーク URL）で、いずれも自作の日本語見出し＋出典ラベル `(Anthropic・英語)`＋原文直リンク＋1 文の読みどころ、本文・画像の転載なし。新規の事実 1 件（判定は動かさない）: changelog のフィード URL だけ `X-Robots-Tag: noindex, nofollow`（記事ページ・一覧ページには無い）。検索エンジン向けの索引拒否で、フィードの取得や記事へのリンクを制限する記述ではないため適合と判定し、anthropic.md と棚卸し表に記録。要判断（継続。棚卸し表の行に記載済み）: claude.com が Consumer Terms の「Services」（Claude.ai 等と associated websites）に含まれるか、公開 RSS の提供が自動アクセスの「明示の許可」に当たるか、要約付き有料配信が claude.dev §2 の「sell」に当たるか。有料 run は要判断で除外されるので着手前の判断でよい。#241 の論点に変化なし | 週次 audit の PR（本履歴・anthropic.md と棚卸し表の再確認日） |
