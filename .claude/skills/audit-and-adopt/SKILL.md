---
name: audit-and-adopt
description: "ループ自身の資産（スキル・ルール・ワークフロー・ドキュメント）を監査し、エコシステムの新機能やベストプラクティスを取り込む。daily-loop の週次ステージ（日曜11時）。「環境を監査して」でも使う。"
---

# audit-and-adopt

プロダクトでなく「ループ自身の環境」を改善対象にする週次ステージ。オーナーの指摘を待たずに、外部視点の批評とエコシステム追従を自動で回す。状態の持ち方と status issue コメントの形式は [.claude/GUARDRAILS.md](../../GUARDRAILS.md) に従う（stage は `audit`）。

日次の reflect-and-improve が拾うのは「その会話で観測された摩擦」。会話の外にある劣化 — マージ済み資産の陳腐化・エコシステムとの乖離・手順の形骸化 — はどのステージも見ていないため、ここが受け持つ。オーナーが指摘するはずだった水準の発見を人間なしで毎週出せていれば成功。

## 手順

5つのレンズを fresh context の subagent で回し、自分は PdM として取捨する。前提として、status issue（番号は `python3 .claude/skills/evaluate-and-triage/scripts/check_state.py` の `status_issue`）の直近の記録（前回監査の end レコードと今週の各ステージのレコード）は `gh api "repos/{owner}/{repo}/issues/<status issue>/comments?since=<8日前のUTC 例 2026-10-03T00:00:00Z>&per_page=100" --jq '.[] | [.created_at, (.body | split("\n\n")[0])] | @tsv'` の1回で取る（最初の空行までを抜く。`split("\n")[0]` だと、JSON が2行に割れたレコード（実測 2026-10-22 の evaluate end）の後半が落ちる。1 週間分は約 85 件・jq 後 60KB 前後で入る（生出力は約 390KB。実測 2026-11-08）。100 件を超えたら `&page=2` を足す。`--paginate` は 2.1.334 で直り、実測 2026-12-06 に 8 ページ 731 件が通った）。前回の記録が「修正 PR で解消」と書いている件は、`gh api repos/{owner}/{repo}/pulls/<n> --jq '{merged,state,labels:[.labels[].name]}'` でマージ状態を確かめてから subagent に渡す（`gh pr view` は GraphQL で 403。実測 2026-10-11: hold 中の #501 を「マージ済み」として渡し、subagent が前提を訂正した）:

1. **資産批評** — `.claude/` 配下と VISION.md / DESIGN.md / README.md から今週の対象を1〜2個選ぶ（前回監査の status 記録を見てローテーション、最終更新が古いものを優先）。外部の専門家として批評させる: 正確性・肥大化・日付つき事実の失効・pin したバージョンの乖離・公式ベストプラクティスとの差分。並行して Claude Code 組み込みの `claude -p '/doctor prompt-audit' --max-turns 60 --output-format text` を1回走らせ、CLAUDE.md・rules・全スキルを横断した失効パス・矛盾の報告を得る（`--max-turns 10` では完走しない。所要 2〜10 分。実行モデルは `claude -p` の既定（実測 2026-11-01・11-08: Sonnet 5.5、11-29: Fable 5.2、12-13: Opus 5.5）で、報告にその旨が出る。stderr に「workspace has not been trusted」で settings.json の permissions.allow を無視した旨が出るが、読み取りだけの監査なので完走には影響しない。Bash の run_in_background で起動し、コマンドに `&` を付けない。`( ... ) &` で包むと外側のシェルが即座に終わって完了通知が先に来て、実際の完了は `pgrep -f "claude -p"` で待つことになる。実測 2026-11-22）。報告の各項目は主張として扱い、現物で裏取りできたものだけ採用する。subagent の報告は返答本文で受け取る（scratchpad へのレポートファイルの Write は harness が「report files are not allowed」で拒むことがある。実測 2026-10-25: 6 本中 2 本）
2. **エコシステム** — Claude Code の changelog（https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md）・公式 docs（https://code.claude.com/docs/）・公式スキル集（https://github.com/anthropics/skills。この repo 以外への `gh api repos/...` はスコープ外で 403 になるので、一覧と更新履歴は `git clone --depth 1` で取る。実測 2026-12-13）を確認させ、この repo が使っていない有用な新機能・取り込む価値のある外部スキルを採用判断つきで報告させる。Claude Code の外も対象にする: ループが今やっている作業や人間に残っている作業を肩代わりできるツール（GitHub App・Action・外部サービス。依存更新の Renovate が先例）があれば、導入の issue として提案する。判断の物差しは GUARDRAILS の設計原則と DESIGN.md（目新しさより整合を優先）。毎回必ず見るのはループ自身が動くモデルの世代で、[README.md](../../../README.md) の trigger 定義にあるモデル指定の方針と、各 trigger の実際の指定を突き合わせる（現行世代の正は live docs の `https://platform.claude.com/docs/en/models/overview` と `https://code.claude.com/docs/en/model-config` を直接読む。claude-api スキルの Current Models はキャッシュで1世代遅れうる。記憶で判断しない）。trigger は repo 外にあり人間しか編集できないため、乖離していれば trigger ごとの新旧モデル ID を添えて issue にする（直接は直せない。Claude Code Remote の `update_trigger` は model の変更を「人間が明示的に頼んだとき」に限っているので、ループは自分では呼ばず、`ask_owner` の承認カード経路が使えるかは #568 でオーナーに委ねている。実測 2026-11-29）
3. **プロセス監査** — 直近1週間のマージ済み PR が無ければ subagent を起動せず「該当なし」とする（早期終了の原則）。あれば、それらと status issue の記録を、各スキルが定める手順の痕跡（UI PR のスクショ確認コメント、複数案の検討記録、reflect の実施、issue の受け入れ条件との突合コメント）と照合させ、手順が守られなかった事例を挙げさせる。違反には「なぜ守られなかったか」の仮説（手順が重い・曖昧・知られていない）まで付けさせる。違反に数えるのは、そのスキルの SKILL.md か rules に規定が実在する痕跡だけで、規定の有無は subagent に行番号で引かせる（規定が無い期待を違反に数えると、原因を別の PR に誤って帰属させる。実測 2026-10-18: 「合格コメントの PR 側欠落」を3週続けて違反に数え #501 の未マージを原因としていたが、review-and-merge の合格分岐にその規定は無かった）
4. **プロダクト監査** — [audit スキル](../audit/SKILL.md)を引数なしで実行する。該当監査の選定（再監査トリガーと履歴の突合）・実行・記録はスキル側が担い、該当が無ければ「該当なし」で戻る。対象はループ環境でなくプロダクト・事業側（法務・収益化準備など）で、環境しか見ないレンズ1〜3の死角をここで受け持つ。この run が push できる branch は1本なので、audit スキルの修正 PR は subagent に作らせず、worktree でローカル branch に commit だけさせて（branch 名・SHA を報告）、cherry-pick で自分の修正 PR に同梱する。cherry-pick が conflict したら、解消して `--continue` した後に `git log -1` でその commit が入ったかを確かめる（実測 2026-11-22: 監査履歴表の末尾行で conflict し、`--continue` 後も commit が作られず、staged のまま次の commit に吸収されて元のメッセージが消えた）（audit スキル単体の「DRAFT PR にして ready 化」は手動実行向け）
5. **PR 在庫** — `python3 .claude/skills/audit-and-adopt/scripts/pr_stock.py` の分類に従って、溜まった open PR を動かす。どのカテゴリも空なら subagent を起動せず「該当なし」とする。このレンズの出力は close・ready 化・DM・修正 PR のいずれかにし、下の取捨の基準にある cap 超過時の見送りは当てはめない（記録だけに終わると、在庫は誰にも動かされない。2026-10-12 実測: open PR 15件のうち13件がオーナー待ちか担当なしだった）
   - `superseded` → 後継へのリンクをコメントして close する
   - `stale_drafts` → 中身が今の main に対しても正しく完成していれば ready 化して review に渡す。そうでなければ、PR が残そうとした事実や未完の作業を issue に残し（学びを残す起票は GUARDRAILS の保全分なので、cap 超過でも行う）、close はオーナーへの DM で依頼する（人間が作った PR の close も PR へのコメントも、auto mode の分類器が External System Writes として拒む。実測 2026-10-25 #557: `PATCH pulls/{n} state=closed` と `POST issues/{n}/comments` の両方が拒否され、issue #596 の起票だけ通った）
   - `hold` → PR ごとに subagent へ、今の main に対する推奨（merge / close / 直してから merge / 分割）と根拠を調べさせる。同じ head SHA に一次レビューのコメントがあれば判定はそれを使い、調べるのはその後に変わったこと（main との conflict、前提の失効）だけにする。同じファイルを触る PR のマージ順も付けた判断リストにまとめ、status の end コメントに載せ、Slack が使えればオーナーに DM で1通送る。hold PR 自体には commit を積まない（後継に取り込んだループ自身の PR の close は下の取捨の基準に従う）
   - `stalled` → 本来動かしているはずのステージ（ready なら review、linked issue が open な draft なら develop）が拾わなかった原因を調べ、手順の不備が原因なら直す PR を出す
   - `summary` を status の end コメントに載せ、前回の audit の記録と比べる。open PR 数や最古の日数が増えていれば、その原因も `stalled` と同じく調べる

取捨の基準: 観測された問題・確実な失効だけ拾い、推測的な改善は捨てる。軽微で確実な修正（バージョン更新・失効した記述の訂正）は直接 DRAFT PR にして ready 化する。自分の PR に保護パス（GUARDRAILS の `protected_paths`）の変更を入れない。保護パスの修正が要るときは、その修正だけを単独の PR にする issue を起こして develop に渡す（保護パスは人間のマージ判断が律速なので、人間が読む PR は保護パスのファイルだけの最小の diff にする）。保護パス由来の `hold` で待つ open PR の diff を自分の PR に取り込まない（hold PR 自体にも commit を積まない。人間が理由を書いて止めた hold は触らない）。hold PR が main と conflict したら、保護パス外の部分だけを main に rebase した後継 PR（通常 PR として review がマージする）を自分の PR として出し、保護パス部分は単独の後継 PR を出す issue にする。旧 PR は後継のマージで close される（body 冒頭に「PR #n の後継」）。hold PR の diff を取り込んだ大きな PR は、人間が判断する前に保護パス外の高頻度変更ファイル（notes・m5 doc）で main と conflict し、保護パスの小さな diff が埋もれて判断されない（実測 2026-10-25〜11-15: 統合 PR 4 代 #597→#622→#641→#656 が 1 本もマージされず、オーナーは小さな PR だけを人手マージした）。判断が要るものは issue にする（書式・上限は evaluate-and-triage の新規 issue と同じ。上限は日単位で evaluate と共有なので、当日の作成済み件数を差し引く。cap 超過時は見送り、status 記録に残す）。ビジョン・フェーズに関わる提案は VISION.md の更新 PR。該当なしのレンズは無理に絞り出さず「該当なし」でよい。

PR を作成したら `python3 .claude/scripts/check_protected_paths.py --diff origin/main` で保護パスへの該当を確認し、該当してしまった場合（audit スキルの修正が terms.md 等に及ぶときなど）は該当ファイルと理由を PR にコメントする。`hold` ラベルは付けず、マージもしない (保護パスは review が毎 run diff から機械判定して自分で付ける。先回りすると review はそれを「人間が止めた PR」として素通りし、review の一次レビューもオーナーへの通知も無いまま人間待ちになる。実測 #396)

## 完了条件

- 5レンズの結果がそれぞれ issue / PR / close / DM / status 記録の「該当なし」のいずれかに落ちている
- status issue に開始と終了の各1コメント（1行目 JSON、stage は `audit`。選んだ監査対象と結果の要約を summary に）
- 最後に reflect-and-improve を実行し、作成した改善 PR を ready 化する（次の review run のレビュー対象になる）
