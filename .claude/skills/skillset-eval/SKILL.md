---
name: skillset-eval
description: AI の開発スキルセット（pstack・gstack・自前の原則など）を、自分たちの repo の merge 済み PR を題材にしたブラインド再実装で比べ、指摘ベースの採点とコストでどれを取り入れるかを決める。「スキルセットを比べたい」「pstack と gstack どっちがいい」「skillset-eval を回して」で使う。引数は eval.yaml のパス。
argument-hint: "<eval.yaml のパス> [出力ディレクトリ]"
---

# skillset-eval

merge 済みの PR に紐づく issue だけを各条件のエージェントに渡し、PR が無い状態から作り直させる。出力は書き手を伏せて別の呼び出しが採点し、実際の PR も匿名の候補として同じ基準で採点する。どの repo でも回せる汎用の skill で、repo 固有なのは eval.yaml の `commands`・`env` と、足したい観点だけ。

<constraints>
- 実装側には issue 本文から作った依頼文と、リンク先の仕様（Confluence・Figma）だけを渡す。参考 PR の差分・`private.json`・出力ディレクトリの場所は、依頼文にもエージェントの作業ツリーにも入れない（ブラインドでなくなるため）。Slack は情報源にしない
- 認証は外さない。チームの環境でエージェントが自律的にできることを測るため。答えのリークは防がず transcript から検出して採点から外し（`analyze`）、外への書き込みは `scripts/guard.py` で止める
- ビルド・lint の失敗はランクに入れない。ループが回り切らなかっただけで直しやすく、比べたいのは設計の良さなので、別の列に並べるだけにする
- 評価はヘッドレスだけ。対話前提のスキルは別の軸で評価する。各条件の `entry_prompt` は、そのスキルセットの本来の入口から入り、質問で止まらない文面にする
- 評価する側（この skill を動かしているセッション）のユーザー設定・skill・memory は、評価されるエージェントに入れない。条件ごとに HOME を分けて実行する
- `ref` を省いたスキルセットは最新を取り、使った commit を `variants.json` に残す。結果を読むときは、その版での結果として扱う
</constraints>

## 準備

- eval.yaml は `templates/eval.yaml` をコピーして作り、repo 固有の部分を埋める。`own-principles` の中身は使う人が書く
- `claude -p` を条件ごとの HOME で動かす。macOS では HOME を分けてもキーチェーンのログインが使われる。ただし `claude auth login` のログインは、何十本も session を回す長い実行の途中で切れるので、無人で回す前に、ユーザーに `claude setup-token` で出た長期の token を `CLAUDE_CODE_OAUTH_TOKEN` に入れてもらう（token の値はユーザーが扱う）。切れたら `run`・`reference` はそこで止まり、済んだ回は残るので、ログインし直して同じコマンドで再開する。MCP（Confluence・Figma）は `mcp_config` に渡す設定で認証できる形にする
- 以降のコマンドは `python3 -I <この skill>/scripts/eval.py <command> --config <eval.yaml> --out <出力ディレクトリ>`。出力ディレクトリは `eval-runs/<日付>` にし、再開するときは同じものを渡す。各段階は出力ファイルがあれば飛ばすので、何度実行してもよい

## 段階

1. **候補を集める**（`collect`）: 期間内に merge され issue が紐づく PR を集め、依存更新・リリース作業・大きすぎる PR を外す。候補ごとに `tasks/_candidates/<PR>/` に issue 本文・参考差分・後続 PR の差分を書く
2. **お題を選ぶ**（このセッションが行う）: [references/task-selection.md](references/task-selection.md) に従って issue を評価し、使えるものから種類をそろえて `count` 本を選ぶ。お題ごとに `tasks/<PR>/task.json`・`private.json`・`reference.diff` と、全候補の採否を `tasks/selection.md` に書く。`tasks` で形を確かめる。実行はコストがかかるので、ユーザーと対話しているなら選んだ一覧を見せてから進む
3. **条件の HOME を作る**（`homes` → `doctor`）: スキルセットを取得して条件ごとの HOME に入れる。`doctor` で各 HOME がログインでき、入れた skill が見え、ユーザーの CLAUDE.md が見えないことを確かめる。claude.ai のコネクタ（MCP）は起動から数十秒遅れてつながるので、`doctor` で見えなくても欠けているとは限らない。入れ方は [references/variants.md](references/variants.md)
4. **再実装**（`run`）: お題 × 条件 × 回数を実行する。重いので `--limit` で小さく回してから全体を流す。長くかかる実行は裏で回し、終わりの通知を待つ。シミュレータなど共有の資源を使う repo では、`agent.slots` で並列の枠ごとに別の資源を割り当て、`agent.prompt_note` で使ってよい資源を伝える。伝えないと、エージェントは起動中の別の機体を使い、ほかの作業や並列の実行とぶつかる
5. **実際の PR の証拠**（`reference`）: UI のお題は、実際の PR にも同じ指示でスクリーンショットを撮らせる
6. **計測**（`measure`）: 全候補に lint の自動修正をかけ、ビルド・テストの結果を取る。repo 全体を整形する lint は候補の触っていないファイルまで変えるので、採点にはエージェントが書いたままの差分を使い、lint 後の差分は `diff.lint.patch` に分ける。`commands` は base の tree で一度通ることを確かめてから入れる（通らないと全候補が同じ理由で失敗し、列が意味を持たない）。ランクに入らないので、採点の後に回してよい
7. **採点**（`judge`）: 候補ごとに 1 回ずつ、匿名ラベルで採点させる。観点・重さ・ランクは [references/judging.md](references/judging.md)
8. **レポート**（`report`）: `report.md` と `compare/<PR>.html` を作る。結果をユーザーに伝えるときは、条件ごとの集計に加えて、リークで外した数・質問で止まった数・スキルが実際に呼ばれた回数を必ず添える（これが無いと「スキルセットの差」か「動かし方の差」かを読み分けられない）

`status` でどこまで済んだかを見られる。`analyze` は transcript の解析（指標・リーク・スキルの呼び出し）だけをやり直す。

## 出力

```
<出力ディレクトリ>/
  tasks/candidates.json, selection.md
  tasks/_candidates/<PR>/   issue.md, reference.diff, followup-*.diff, meta.json
  tasks/<PR>/               task.json（実装側に渡す分）, private.json（採点側だけ）, reference.diff
  variants.json             条件ごとのスキルセットの取得元と commit
  runs/<PR>/<条件>/<回>/    prompt.md, transcript.jsonl, diff.raw.patch（採点する差分）, diff.lint.patch, checks.json, metrics.json, evidence/
  runs/<PR>/_reference/0/   実際の PR
  judge/<PR>/               labels.json（匿名ラベルと候補の対応）, C??.json（採点）
  report.md, compare/<PR>.html
```

作業ツリーと条件ごとの HOME は `work_root`（既定は `/var/tmp/skillset-eval/`）に置く。ビルドの中間ファイルは回ごとに 10GB を超えるので、`$EVAL_DERIVED_DATA` は並列の枠ごとに 1 つにして使い回し、採点の tree は採点が済んだら消す。空きが `agent.min_free_gb` を切ったら各段は止まる。Claude Code は作業ディレクトリの親をたどって `.claude/` と `CLAUDE.md` を読むので、本物の HOME の下に置くと評価する側の設定が全条件に入る。出力ディレクトリの外に置くのは、エージェントが親ディレクトリをたどって答えを見つけないようにするため。
