# お題の選び方と書き方

結果は issue の書き方に大きく左右されるので、問題として使える issue だけをお題にする。

## issue を評価する

`tasks/_candidates/<PR>/issue.md` を読み、リンク先の Confluence・Figma があれば MCP で読む（実装側も読めるので、仕様として扱ってよい）。参考差分（`reference.diff`）は、評価と依頼文づくりの間は見ない（見ると、答えに寄せた依頼文になるため）。次をすべて満たすものを `use` にする。

| 基準 | 使える | 使えない |
|---|---|---|
| 要件が明確 | 何をどう変えるかが、issue とリンク先の仕様で分かる | 「いい感じに直す」だけ |
| 確かめられる | ビルド・テスト・受け入れ条件・画面（Figma との比較）で判定できる | 何をもって完了かが書いていない |
| 1 つの PR で完結 | その PR だけで要件を満たす | 複数の PR にまたがる |
| Slack・口頭に頼らない | issue とリンク先で意図が分かる | Slack や口頭の合意が前提 |
| 答えを書きすぎていない | やりたいことが中心 | 実装手順がほぼ書いてある |

`use` の中から、`kinds` の種類が偏らないように `count` 本を選ぶ。後続 PR（`followup-*.diff`）がある候補を優先する。

## 後から分かった問題点

後続 PR があれば、評価の最後に読んで理由を分類する。

- 後で設計を直した PR・バグを直した PR: 直した内容を「後から分かった問題点」として `private.json` の `known_issues` に書く
- リバート: 理由がバグや設計など、コードにあるなら `known_issues` に書く。リリース時期や仕様の判断など、コードの外の理由なら書かず、通常のお題として扱う。理由が読み取れないときも書かない
- `known_issues` は、後の設計を正解として書かない。「何が問題だったか」だけを書く（採点では、同じ問題を作っていないかだけを見るため）

## ファイルの形

`tasks/<PR>/task.json`（実装側に渡る情報の元）:

```json
{
  "pr": 1234,
  "issues": [1200],
  "kind": "bugfix",
  "ui": true,
  "base_commit": "<meta.json の base_commit>",
  "prompt": "<依頼文>",
  "acceptance": ["<受け入れ条件>"],
  "links": ["<issue にある Confluence・Figma の URL>"]
}
```

- `prompt` は issue のタイトルと本文から作る。issue から読み取れる前提（対象の画面やモジュール名など）だけを補い、issue のコメントは使わない。リンク先の URL はそのまま残す（実装側が読みに行けるように）。issue 番号と PR 番号は書かない（番号から実際の PR をたどれるため）
- `acceptance` は issue から読み取れる条件だけにする。足りなければ `use` にしない
- `ui` は画面の見た目や操作が変わるお題なら true。true のお題は、実装側と実際の PR の両方にスクリーンショットを撮らせる

`tasks/<PR>/private.json`（採点側だけが使う）:

```json
{
  "merge_commit": "<meta.json の merge_commit>",
  "head_ref": "<meta.json の head_ref>",
  "change_scenarios": ["<将来ありそうな仕様変更を 2〜3 個>"],
  "known_issues": ["<後から分かった問題点。無ければ空>"],
  "issue_review": {"verdict": "use", "reason": "<判断の理由>", "model": "<評価したモデル>"}
}
```

- `change_scenarios` は、そのお題の機能に将来ありそうな仕様変更を、全候補で同じものとして 2〜3 個書く（表示する条件が 1 つ増える、一覧の項目が 1 つ増える、など）。実装側には渡さない（渡すとそれに合わせて作れてしまうため）
- `reference.diff` は `tasks/_candidates/<PR>/` からコピーする

`tasks/selection.md` には、全候補について採否・種類・理由を 1 行ずつ書く。
