# daily-loop ガードレール

毎日の自動ループが従う上限と保護対象。各スキルのスクリプトがこの yaml ブロックを読む。ループ自身はこのファイルを変更しない（変更 PR は必ず人間がマージする）。

```yaml
max_new_issues_per_day: 3      # 探索的な起票の上限（evaluate と週次 audit が日単位で共有）。review の保全の起票は含まない
open_issue_cap: 10             # open issue（status issue と bot の issue を除く。hold は数える）がこれを超えたらグルーミングのみ。review の起票も数える
quiescence_minutes: 30         # マージ前に PR の最終 commit から置く時間
auto_merge_mode: enabled       # dry-run（判定コメントのみ）| enabled（自動マージ）
protected_paths:               # 触れる PR は auto-merge 禁止 → hold を付けて人間に委ねる
  - .claude/skills/review-and-merge/**
  - .github/workflows/**
  - .claude/GUARDRAILS.md
  - terms.md                   # 法的文書はオーナー承認必須 (#226)
  - privacy.md                 # 同上
```

起票の上限を探索と保全で分けているのは、学びを黙って失うほうが損失が大きいため（要修正だが linked issue の無い PR を close するとき、review は学びを issue に残す）。ただし保全分も `open_issue_cap` には数えるので、review の起票が cap を埋めると翌日の PdM はグルーミングのみになる。

保護パスにこのファイル自身と review-and-merge が含まれるため、安全装置を緩める変更は必ず人間のマージを通る。保護パス内でもバージョン・digest 文字列の置換だけの変更は安全装置を変えないので、スクリプトが見分けて通常のレビューに回す（上流の changelog を確認するのはレビューの仕事）。

信頼の軸は「この repo に書き込める名義か」であり、人間・bot・AI を区別しない。head branch がこの repo にある PR は書き込み権限（オーナーが与えた collaborator 権限や App のインストール）の証明として信頼し、fork からの PR は external として扱う。オーナーが導入したツール（依存更新の Renovate など）が作る PR は、そのツール自身が終端化しないものをループが引き取ってマージまたは close まで運ぶ。各ツールのルールと固有の挙動は README とツールの設定ファイルを正とする。

## 状態の持ち方

GitHub ネイティブの状態だけで回す: PR の draft（作業中・触らない。ただし後継 PR がマージされた draft と、audit-and-adopt の在庫レンズが `stale_drafts` に分類した draft は作業中とみなさず、ready 化か close で終わらせる）/ ready（レビュー・マージ候補）、issue の open / closed、作者の書き込み権限（PR は head branch の所在、issue は author_association。issue 側は bot のトラッキング issue を実装対象から外すため未移行）、linked PR、タイムスタンプ。専用ラベルは `hold`（自動処理を止めて人間が見る。人間・ループのどちらが付けてもよく、理由をコメントに書く）の1つだけ。優先度・進捗・完了をラベルやカウンタで管理しない。

status issue（📊 daily-loop status）へのコメントは1行目を JSON にする（例: `{"stage": "develop", "phase": "end", "ok": true, "summary": "#26 実装 → PR #27"}`。stage は evaluate / develop / review / audit（週次）。スクリプトがこれを読んで前日の健全性を機械判定する（audit は週次のため健全性集計の対象外）。

全アクションがオーナー名義のため GitHub 通知は発生しない。人間の対応が必要になったとき（緊急 issue の起票・保護パスへの hold・revert 実行）は、Slack ツールが使えればオーナーに DM で1通知する。

## コンテンツの権利ガードレール

配信する文章は「事実は自由、表現は保護」の原則で書く。見出し・リンクによる所在表示は検索サービスと同様に原則適法だが、要約は厚くするほど原文の翻案（著作権侵害）に近づく。価値は要約の詳しさではなく選定と導線で出す。

- リード・読みどころ・要約は事実と論点の抽出に限る。原文の構成・修辞をなぞる詳細要約や逐語訳はしない
- 記事本文・記事画像は転載せず、リンクで原文に誘導する
- ソースの利用規約（RSS の商用利用条件等）の整理は収益化（課金・広告いずれの形でも）前に人間が行う

## 設計原則（ループを改善するときの憲法）

- 決定的な処理（抽出・フィルタ・分類・状態確認）はスクリプトに寄せ、LLM には判断だけさせる
- プロダクトを前進させるものは、人間・bot・AI を問わず最大限使う。既存ツールが終端化しない仕事はループが引き取り、足りないツール（GitHub App・Action・外部サービス）は導入を提案する。信頼の軸は名義の種類でなく、書き込み権限と変更内容
- 人間にしかできない判断を `hold` で依頼するときは、その判断に使う観点を監査定義（[audit スキル](skills/audit/SKILL.md)の `audits/`）として資産化する。人間の判断は一度きりでも観点は再利用でき、次回から AI が一次レビューを再現できる
- スキルは誰の好みでも動く汎用の仕組みに保つ。特定ユーザの興味・好みはデータ（preferences.md 等）に置き、スキルやスクリプトに焼き込まない
- 状態は GitHub ネイティブなもので表し、専用のラベル・プロトコル・カウンタを増やさない
- 各スキルは最小の高信号トークン集合に保ち、観測された失敗モードに対してのみ追記する
- 複雑さを増すのは、単純な解が不十分だと観測されたときだけ
- 対象が無い日は subagent を起動せず早期終了する
- スクリプトやガードレールは「モデルにできないこと」の仮定。定期的に見直し、不要になった足場は剥がす
- 利用上限が逼迫しているときは配信（publish-pages）を内部ステージ（develop / review / audit）より優先する。trigger の実行順（README「毎日の自動ループ」の定義表: publish → evaluate → develop → review）は配信を先に置いているが、週次上限の枯渇は日内の順序と無関係に全ステージを落とすため、この順序だけでは配信は守られない（#421 の実測: 9/25 は先頭の publish ごと落ちた）。trigger は human のみ編集できるため、ループが実行中に他ステージを動的に止めることもできない。上限そのものの調整（1日の run 数・コンテキスト量の削減、上限の引き上げ）はオーナー判断（#421）

一次ソース: [Effective harnesses for long-running agents](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) / [Harness design for long-running apps](https://www.anthropic.com/research/harness-design-long-running-apps) / [Building effective agents](https://www.anthropic.com/research/building-effective-agents) / [Context engineering](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) / [Skill best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) / [Writing tools for agents](https://www.anthropic.com/research/writing-tools-for-agents)
