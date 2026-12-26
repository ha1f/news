# 条件（variants）の用意

どの条件も、repo にあるチームの CLAUDE.md と `.claude/` を共通の土台にして、その上に足すものだけを変える。

## HOME を分ける理由

条件ごとに `work_root/homes/<条件>/` を HOME にして `claude -p` を動かす。

- 評価する側のユーザー設定・skill・rules・memory が入らない（`~/.claude` ごと別になる）
- スキルセットの多くは `~/.claude/skills/...` のような固定のパスを前提にしているので、プロジェクト単位では入らない。HOME ごと分ければ、本来の入れ方のまま試せる
- `home_links` に書いたもの（既定は `Library`・`.gitconfig`・`.config/gh`・`.ssh`）だけは本物の HOME へ symlink する。ビルドのキャッシュ・シミュレータ・GitHub の認証を共有するため

Claude Code のログインは、macOS ではキーチェーンにあるので HOME を分けても共有される。キーチェーンを使えない環境では `CLAUDE_CODE_OAUTH_TOKEN` を環境変数で渡す。

## 条件の書き方

`eval.yaml` の `variants` に、条件ごとに次を書く。

- `source` と `ref`: スキルセットの取得元。`homes` が `work_root/skillsets/<条件>` に clone し、`$SKILLSET_DIR` として `install` に渡す
- `install`: その HOME でスキルセットを入れるシェルのコマンド。スキルセットの README にある入れ方に従い、対話が必要な初期設定は評価用の答えで済ませる。自動で済ませられないものは、実行前の確認でまとめてユーザーに聞く
- `home_files`: HOME に置くファイル（初期設定の結果を固定で置くときに使う）
- `env`: その条件のエージェントにだけ渡す環境変数
- `entry_prompt`: 依頼文の前に付ける入口。そのスキルセットの本来の使い方から入る文面にし、無人で最後まで進めること・push や PR 作成をしないことを、そのスキルセットの言葉で書く
- `claude_md_append`: repo の CLAUDE.md の末尾に足すファイル（自前の原則など）。ベースのコミットに含めるので、差分には出ない
- `model`: スキルセットが既定のモデルを変える前提なら指定する。指定が無ければ `agent.model`

スキルセットがサブエージェントで別のモデルを呼ぶのは、そのスキルセットの実力に含める。使ったモデルとコストは `metrics.json` の `models` に残る。使えないモデル（契約していない他社のモデルなど）を既定で呼ぶスキルセットは、`home_files` で使えるモデルに置き換えた設定を置く。

## 確かめること

`doctor` は条件ごとに、ログインできるか、どの skill と MCP が見えるか、ユーザーの CLAUDE.md が見えていないかを答えさせる。入れたはずの skill が見えない条件は、そのまま走らせると team-current と同じものを測ることになるので、直してから `run` に進む。

`run` の後は `metrics.json` の `skills` で、スキルセットの skill が実際に呼ばれたかを見る。呼ばれていない条件は、`entry_prompt` を見直す。
