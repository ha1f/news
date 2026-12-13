---
name: publish-pages
model: opus
description: "ニュースキュレーションを実行し、GitHub Pagesにデプロイする。daily-loop の 9 時ステージ（trigger `/publish-pages`）と、手動で「今日のニュースを配信して」「Pages にデプロイして」で使う"
---

# GitHub Pages デプロイ

`/curate-news` でニュースキュレーションを実行し、結果を main ブランチ向けの PR として作成・マージする。マージされると GitHub Pages に自動デプロイされる。

## 引数

スキルの `args` でプロファイルを指定できる。

- 引数なし → デフォルト + `profiles/*.md` の全プロファイル（`--all-profiles` と同じ）
- `--profile designer` → 指定プロファイルのみ
- `--all-profiles` → 引数なしと同じ（後方互換のエイリアス）

## 手順

### 1. プロファイルの決定

`{YYYY-MM-DD}` は JST (Asia/Tokyo) 基準の日付とする。推測せず、以下のコマンドで取得する:
```bash
TZ=Asia/Tokyo date +%F
```

引数に応じてキュレーション対象を決める:
- `--profile {name}` → `["{name}"]`
- それ以外（引数なし / `--all-profiles`） → デフォルト (`null`) + `profiles/*.md` から取得した名前のリスト:
  ```bash
  ls .claude/skills/curate-news/profiles/*.md 2>/dev/null | xargs -I{} basename {} .md
  ```
  プロファイルが存在しなければ `[null]`（デフォルト1件のみ）。

以降、このリストの各要素を「対象プロファイル」と呼ぶ。`null` はデフォルトプロファイルを表す。

過去の日付の `pages/` PR がマージされずに open のまま残っていれば（`hold` 付きも含む）、その `_posts/` を作業ツリーに未追跡のまま置いてからステップ2に進む。既出の判定（curate-news のサマリー・ステップ4の `check_repeat_urls.py` / `check_topic_repeats.py`）は作業ツリーの `_posts/` しか見ないので、置かないと人のマージ待ちの日に載せた記事を翌日また載せる（実測 2026-11-13: #647・#649 が未マージのまま、main だけを見た選定に既出 URL 5件と同じ出来事4項目が混ざった）。置いたファイルはステップ5の `git add` の前に消す:

```bash
git fetch origin main
for b in $(gh api "repos/{owner}/{repo}/pulls?state=open&per_page=100" --jq '.[].head.ref | select(startswith("pages/"))'); do
  git fetch -q origin "$b"
  for f in $(git diff --name-only --diff-filter=A origin/main...FETCH_HEAD -- _posts/ | grep -v "^_posts/{YYYY-MM-DD}-"); do git show "FETCH_HEAD:$f" > "$f"; done
done
git status --short _posts/   # 置いたファイルを控える
```

### 2. `/curate-news` の実行

キュレーションはコンテキストを大きく消費するので、オーケストレータ自身は実行せず、対象プロファイル1件につき fresh context の subagent を `subagent_type: curate-runner` で1つ、並列に起動する（1件のみの場合も同様）。`curate-runner`（`.claude/agents/curate-runner.md`）はツールを curate-news が使うものに絞った agent で、起動時に読み込むツール定義を減らす（費用と品質の実測は `docs/m5-paid-delivery.md`、#670）。Agent ツールが `curate-runner` を not found で拒否したときは（実測 2026-11-18。現行の sub-agents docs は定義の変更を数秒で拾うとしているので、再発したら notes に記録する）、配信を止めずに `subagent_type` を付けずに起動する（その日の subagent はセッションのモデルで動く）。指示は次のテンプレートの `{name}` と `{YYYY-MM-DD}` を**実値に置換してから**渡す。デフォルトプロファイルには1文目を「`curate-news` スキルを Skill ツールで引数なしで実行する。」に差し替える:

> `curate-news` スキルを Skill ツールで `--profile {name}` を `args` に渡して実行する。日付はこの指示で渡した `{YYYY-MM-DD}` を使い、ステップ6で再計算しない。完了したら、ステップ6「結果の保存」で**自分が書き出した**ファイルのフルパスを報告する。`ls` で探さないこと（同じ日付のファイルが他プロファイルの分も並ぶため、自分の出力を判別できない）。

プロファイルと出力ファイルの対応はディスパッチした時点で決まっている。各 subagent が報告したパスを記録し、Read で内容を読み込む（ステップ3で使うステムは basename から取る）。

同じソース・カテゴリを複数の subagent が同時に取りにいっても、`fetch_feeds.py` 経由ならキャッシュキー単位のロックで直列化され、重複リクエストも壊れたキャッシュも出ない。

### 3. ブランチの作成

現在のブランチを確認してから、最新の origin/main からトピックブランチを作成する。

対象が1件の場合はステムをブランチ名に使う。複数の場合は日付ベースにする:
- 1件: `pages/{ステム}`
- 複数: `pages/{YYYY-MM-DD}-multi`

```bash
git branch --show-current
git fetch origin main
git checkout -b pages/{ブランチ名} origin/main
```

同日に再実行した場合、同名ブランチが既に存在する。その場合は `git checkout pages/{ブランチ名}` で切り替え、既存の PR が自動更新される。

### 4. 投稿ファイルの作成

各プロファイルの出力内容を Jekyll の投稿形式に変換して `_posts/` に配置する。

ファイルパス:
- デフォルト: `_posts/{YYYY-MM-DD}-news.md`
- 名前付き: `_posts/{YYYY-MM-DD}-news-{profile}.md`

ファイル名の `{YYYY-MM-DD}` と以下の `date` は、**すべてステップ 1 で確定した JST 基準の日付**を使い回す。

フロントマターの `title` は記事ページの見出し・一覧・OGP・RSS に共通で使われる。リード文と記事一覧を読み、その日いちばん大きい話題を凝縮した見出しを日本語で作る（見出し部分で15〜30字が目安。`（{表示名}）` は字数に数えない。定型の言い回しに当てはめず、実際の内容から判断する）。**日付は入れない**（一覧のバッジと記事ページの `<time>` で別途出るため、入れると隣接して二重に表示される。#341）。本文はリード文から始める（curate-news 出力の先頭にある `## ニュース (...)` 見出し行はタイトルと重複するので含めない）。

番号付きの記事1本ずつに、以下のトピック一覧からその記事の**主題**にあたるものを1〜2個（多くて3個、該当なしは空配列）選び、記事の順に1行ずつ `article_tags:` に並べる（行数は記事の本数と一致させる）。`tags:` はその和集合をこの一覧の順で書く。アーカイブの絞り込みは記事単位で当てるので、周辺要素で付けると（AI 企業の資金調達に `AI`、ソフトの話なら何でも `開発`）主要トピックで絞っても減らなくなる（#354）。括弧内を境界とする（過去分の遡及分類もこの基準で付けた）:

`AI`（AI のモデル・製品・研究・利用が論点） / `開発`（ソフトウェア開発・言語・開発ツール・インフラ運用） / `セキュリティ` / `ビジネス`（企業の戦略・買収・決算・資金調達） / `科学`（研究・宇宙・医療） / `デザイン`（UI/UX・グラフィック・プロダクト） / `経済`（マクロ経済・市場・金融政策） / `ハードウェア`（半導体・デバイス） / `社会`（政策・規制・法律・事件・暮らし）

curate-news の出力の末尾にある `セレンディピティ枠: {番号, ...}` 行は本文に入れず、同じ番号を `serendipity: [{番号, ...}]` としてフロントマターに写す（記事ページがその番号の記事に「興味の外から、視野を広げる1本」と出す #619）。この行が無い日は `serendipity:` も書かない。後で項目を削ったら、番号を削った後の位置に付け直す（削った記事の番号は外し、それより後ろの番号は1つずつ詰める）。`follow_ups:` は下の「続報の着地点」で埋める（続報の無い日は書かない）。

デフォルトプロファイル:
```yaml
---
layout: post
title: "{その日の内容から作った見出し}"
date: {YYYY-MM-DD}
tags: [{article_tags の和集合をカンマ区切り}]
serendipity: [{セレンディピティ枠の番号}]
follow_ups: {{今回の記事番号}: {前回の記事番号}, ...}
article_tags:
  - [{1本目のトピック}]
  - [{2本目のトピック}]
---

{リード文から始まる本文}
```

名前付きプロファイル（見出し末尾にプロファイルの日本語表示名を付加し、同日の他プロファイル記事と区別する）。`{表示名}` は `profiles/{name}.md` の `title` フロントマターから取得する（例: engineer → ソフトウェアエンジニア）:
```yaml
---
layout: post
title: "{その日の内容から作った見出し}（{表示名}）"
date: {YYYY-MM-DD}
profile: {name}
tags: [{article_tags の和集合をカンマ区切り}]
serendipity: [{セレンディピティ枠の番号}]
follow_ups: {{今回の記事番号}: {前回の記事番号}, ...}
shared_with_main: {{この投稿の記事番号}: {メインの記事番号}, ...}
article_tags:
  - [{1本目のトピック}]
---

{リード文から始まる本文}
```

投稿ファイルを作ったら、まず過去の日付の投稿に載せた URL が混ざっていないかを確かめ（下の `check_repeat_urls.py`）、出た項目は削る（`article_tags` の同じ行も消し、`serendipity` と `shared_with_main` の番号も付け直し、リードや `title` がその記事に触れていれば残った記事で書き直す。本数は10件程度なので1〜2本減っても埋め直さない。候補のサマリーは既出を外して出すので、ここで出るのは選定がサマリーを経由しなかったときだけ）。続けて、各項目の読みどころとソース表記を確認する。読みどころが「読みどころなし」または「出どころの紹介だけ」なら、curate-news の「読みどころ」節に従って記事ページから事実を取り直す（取れなければその項目を差し替え、`article_tags` の同じ位置も付け直す。差し替えた項目が `serendipity` の番号に入っていれば、新しい記事も興味の外から選んだときだけ残し、そうでなければ外す）。ソース表記が1件でも落ちているか、下の `check_source_hints.py` が NG・WARN（一覧に無いサイトの言語）を出したら、curate-news の「ソース名と読者向け属性」節に従って補う・直す。いずれも解消してから次へ進む（WARN は同節の処置を終えたら解消とみなす。robots.txt 拒否の WARN は再実行しても消えない）。引数なしで実行すると内部で当日 JST の日付を再計算してしまい、JST 日跨ぎで対象ファイルが見つからず空振り exit 1 になる（ステップ 1 で確定した日付を使い回す方針に反する）ため、確定済みの `{YYYY-MM-DD}` を明示して渡す:

```bash
python3 .claude/scripts/check_repeat_urls.py _posts/{YYYY-MM-DD}-*.md
python3 .claude/scripts/check_topic_repeats.py _posts/{YYYY-MM-DD}-*.md
python3 .claude/scripts/check_article_notes.py _posts/{YYYY-MM-DD}-*.md
python3 .claude/scripts/check_source_hints.py --probe-lang _posts/{YYYY-MM-DD}-*.md
python3 .claude/scripts/check_post_titles.py _posts/{YYYY-MM-DD}-*.md
python3 .claude/scripts/check_article_tags.py _posts/{YYYY-MM-DD}-*.md
python3 .claude/scripts/check_tool_artifacts.py _posts/{YYYY-MM-DD}-*.md
python3 .claude/scripts/check_name_variants.py _posts/{YYYY-MM-DD}-*.md
python3 .claude/scripts/check_lead_paywall.py _posts/{YYYY-MM-DD}-*.md
python3 .claude/scripts/check_serendipity_topic.py _posts/{YYYY-MM-DD}-*.md
python3 .claude/scripts/check_shared_with_main.py _posts/{YYYY-MM-DD}-*.md
```

`check_lead_paywall.py` が `NG` 行（先頭3本のうち2本以上が会員限定）を出したら、名指しされた会員限定の項目のうちいちばん大きいニュースを1本だけ残して、残りを4本目より後ろへ移し（項目は落とさない。どこへ移すかは curate-news の「記事の並び順」節の流れで決める）、0件になるまで走らせ直す。番号は本文の上からの位置なので、移した項目に合わせて `article_tags` の行、`serendipity` の番号、`follow_ups` の今回の記事番号、`shared_with_main` の番号（メインを動かしたら値も）を付け直し、`check_article_tags.py` と `check_topic_repeats.py` も走らせ直す（`article_tags` は本数が合っていれば中身がずれていても検査を通り、別の記事にトピックが付いて表示されるので、行の中身が移した項目のものか目で確かめる）。

`check_serendipity_topic.py` が `NG` 行（職種フィードの `serendipity` に、配信ページの `topics` の先頭のトピックを `article_tags` に持つ記事が入っている #718）を出したら、その番号を `serendipity` から外す（記事は残す。看板のトピックの記事なのでフィードの中身としては合っている）。タグは記事の主題だけで決まるので、検査を通すためにタグを外さない（外すとその記事が看板のトピックの絞り込みから漏れる）。`serendipity` が空になったら行ごと消す。0件になるまで走らせ直す。

`check_name_variants.py` が `NG` 行（`「アンソロピック」→「Anthropic」` の形）を出したら、その行の揺れを `→` の後ろの形に書き換え、0件になるまで走らせ直す（`title`・リード・見出し・読みどころのどこに出ても同じ。表は curate-news の `references/names.md` #664）。表の人物と別人の同姓（ジェンスン・フアン以外の「ファン氏」など）を指す NG だけは直さずに残し、終了コード 1 のまま進めてよい。

`check_tool_artifacts.py` が「ツール呼び出し構文が残っています」の `NG` 行を出したら（終了コード 1）、その行の `</content>` 等を本文から消し、0件になるまで走らせ直す（同じ日の全プロファイルにまとめて出るので、1本直して終わりにならない。CI の "Check article quality" も全投稿に当てて止める）。

`check_topic_repeats.py` は URL が違っても、同じフィードの直近14日に載せた項目のうち固有名の重なるもの（1項目につき点数順に3件まで）を「要判断」として出す（読みどころが「続報（」で始まる項目は出さない）。出た組は今回と前回の読みどころを並べて1組ずつ判断し、curate-news 4a のトピック重複チェックと同じ扱いにする: 同じ出来事で重要な新事実や進展が無ければ項目を削る（後始末は既出 URL と同じ）、あれば読みどころの冒頭に「続報（M/D掲載）。」を足し（M/D は同じ出来事をこのフィードに載せた前回のうち直近の日付）、前回と食い違う事実はどちらが正しいか原文で確かめて書く。別の話題なら何もしない（重なった語が一般名詞や同じ会社名だけの組は多い。終了コード 1 が残るのはそのため）。

同じスクリプトは「続報の指し先」も出す。読みどころが「続報（M/D掲載）」「続報（起業家 M/D掲載）」で始まる項目のうち、ビルド時のリンク先（名前が無ければ同じフィード、あれば名前のフィードのその日の投稿）に固有名の重なる項目が無いものと、リンク先の投稿が無いもの、表記の形が崩れてリンクにならないもの（全角スペース・名前の後置など）だ（#659）。出た項目はリンク先の投稿を開いて同じ出来事の見出しを探し、あれば何もしない（表記揺れで点数が届かないだけの組も出る）。無ければ、添えて出る「候補」の表記のうち同じ出来事を載せたものに書き換える（候補はこのフィードの掲載＝名前の無い表記を新しい順に先に、続けて別フィードの掲載を点数順に並べる。curate-news 4a と同じく、名前の無い表記があればその直近を、無ければ別フィードの直近を選ぶ）。候補にも無ければ（候補は直近14日と固有名の重なりだけで探す）、curate-news 4a の掲載済みヘッドラインから前回の日付とフィードを探して同じ規則で書き直す。

同じスクリプトは「続報の着地点」も出す（#712）。続報の日付のリンクは、front matter の `follow_ups: {今回の記事番号: 前回の記事番号}` に番号があればリンク先のページの前回の記事に、無ければページの先頭に着く（例: 1本目と4本目が続報なら `follow_ups: {1: 3, 4: 1}`。番号は `serendipity` と同じく本文の上からの位置）。「未指定」と出た項目は、添えて出るリンク先の投稿の記事の候補から前回の記事を選んで書く。候補は点数順だが、続報は見出しの言い回しが前回と変わることが多いので最高点が前回の記事とは限らない（実例は `check_topic_repeats.py` の docstring）。読みどころまで読んで同じ出来事の記事を選び、候補に無ければリンク先の投稿を開いて探す。見つからなければ書かない（リンクは今までどおりページの先頭に着く。別の記事を指すより害が小さい）。`NG 続報の着地点` は番号の誤り（リンク先の記事数を超える・続報でない記事の番号・形の崩れ）なので直す。項目を削って番号を詰めたら `follow_ups` の今回の記事番号も詰め、続報の表記（日付・フィード名）を書き換えたらその項目の前回の記事番号を選び直して、走らせ直す。

`check_shared_with_main.py` は、名前付きプロファイルの項目のうちメインと URL が違うのに同じ日のメインの項目と固有名が重なるものを「要判断」として出す（#742。記事ページは URL の一致と front matter の `shared_with_main: {この投稿の記事番号: メインの記事番号}` で「メインにも掲載」を付け、「このプロファイルだけ」の数から外す）。出た項目は両方の見出しと読みどころを並べ、見出しの主題が同じ出来事（同じ発表・事件・決定。解説や検証の記事でも、見出しがその出来事を主題にしていれば含める）なら `shared_with_main` に番号を書く。同じ会社・同じ技術語が出るだけの別の話は書かない（誤って書くと、読者はその記事をメインで読んだものとして飛ばす。終了コード 1 は残ってよい）。該当が無い日は `shared_with_main:` 自体を書かない。`NG` は番号の誤り（範囲外・固有名が1語も重ならない組）なので直す。番号は本文の上からの位置なので、一覧の他の検査でメインかプロファイルの項目を削ったり並べ替えたりしたら、付け直してこのコマンドを走らせ直す（一覧の最後に置いているのはそのため）。

続けて、デフォルトプロファイルの各項目を**予備知識のない読者として上から読み、「誰が・何を」に口で答える**（#371）。他プロファイルの記事から分かったことは使わず、その面の見出しと読みどころだけで答える。答えられない項目は、curate-news の「各記事の見出し」「読みどころ」節に従って主語か固有名詞の説明を補う（字数は増やさず、詳細を削って入れ替える）。

### 5. コミットと PR 作成

ステップ1で未マージの PR から置いた `_posts/` を先に消し、`git status --short _posts/` に当日の投稿だけが残ったことを確かめてから:

```bash
git add _posts/
git commit -m "Add news curation for {YYYY-MM-DD}"
git push -u origin pages/{ブランチ名}
```

PR タイトル:
- 1件: `ニュース: {YYYY-MM-DD}`
- 複数: `ニュース: {YYYY-MM-DD} ({件数}プロファイル)`

PR は `gh api`（REST）で作る。`gh pr create` を含む `gh pr` / `gh issue` 系は GraphQL なので 403（根拠は `.claude/notes/develop-issue.md` の `gh` の項。`gh` が無いときの代替も同じ項）。

```bash
gh api -X POST repos/{owner}/{repo}/pulls -f base=main -f head="pages/{ブランチ名}" -f title="{タイトル}" -f body="/curate-news の結果を GitHub Pages にデプロイします。"
```

**ここは完了地点ではない。** PR を作った時点では記事はまだ1文字もサイトに出ていない。URL の報告はステップ6を終えてからまとめて行う（実測 2026-09-28: PR 作成の19秒後にセッションが終わり、10時の evaluate が引き取るまで55分間その日の記事がサイトに無かった。#447）。続けてステップ6に入る。

### 6. マージと配信の確認

マージ前に PR の conflict と checks を確認する。conflict は `git merge-tree --write-tree origin/main origin/<head>`（exit 0 で clean）、checks は `jekyll-build-check.yml` の runs 一覧（`gh api "repos/{owner}/{repo}/actions/workflows/jekyll-build-check.yml/runs?per_page=100"` の head_sha ごとの conclusion。`repos/{owner}/{repo}/commits/<head の40桁 SHA>/check-runs` でも引ける）。pending なら `python3 .claude/scripts/wait_for_run.py jekyll-build-check.yml <head の40桁 SHA>` で完了を待つ（ポーリングを手で書かない）。conflict や red があれば直してから次に進む（マージ判定の考え方は review-and-merge スキルのマージ手順を参照）。

checks が green になったら、PR を squash マージする。

```bash
gh api -X PUT repos/{owner}/{repo}/pulls/{n}/merge -f merge_method=squash -f sha=<40桁の head SHA>
```

マージの PUT が実行環境の権限確認（auto mode の分類器）に拒否されたら、別の経路や言い回しで通そうとせず（review-and-merge と同じ方針。#605）、下の「どれかが揃わないまま続けられなくなったとき」の手順で PR にコメントして終える（次の evaluate ステージが `publish_state` の stalled を見て回復する）。マージが 502 で返っても実際には通っていることがある。再実行は `405 Merge already in progress` になるので、PR の state ではなく `git fetch origin main` で main の先頭が進んだかを見る（実測 2026-09-29 PR #460: マージ済みなのに PR の state が 20分以上 `open` のまま、push 起点の pages.yml run も現れなかった）。run が数分経っても現れなければ `gh api -X POST repos/{owner}/{repo}/actions/workflows/pages.yml/dispatches -f ref=main` で手動デプロイし、`open` のまま残った PR は閉じる（`publish_state` が `running` から戻らないため）。branch の削除は repo 設定（`delete_branch_on_merge: true`）が行うので手動で消さない。

マージ後、対応する main のビルド run の完了を待つ:

```bash
git fetch origin main && python3 .claude/scripts/wait_for_run.py pages.yml "$(git rev-parse origin/main)"
```

このスクリプトが SHA の40桁化・run の出現待ち・完了待ちをまとめて面倒を見る（#426。直前の別 run で代用しない）。exit code で分岐する: 0 = success、1 = completed だが failure、2 = SHA を40桁にできない / API に到達できない（`git fetch` し直して再実行）、3 = run が現れない（SHA 違いか workflow が起動していない）、4 = 上限まで待っても未完了。3 なら上段の手動デプロイ（`workflows/pages.yml/dispatches`）に進み、4 なら `--timeout` を延ばして待ち直す（run は在るので手動デプロイを重ねない）。conclusion が failure なら GitHub Pages に壊れた内容がデプロイされている状態なので、原因を直した修正コミットを push するか revert PR を作って自分でマージし、ユーザーに影響と対処を報告する。

最後に、配信できたことを機械で確かめる:

```bash
python3 .claude/skills/evaluate-and-triage/scripts/check_state.py
```

`publish_prs` に自分が作った PR（`head_ref` が今回のブランチ）が残っていればステップ6の頭に戻る。過去の `pages/` PR は publish が触る対象ではない（`hold` / draft は人の預かり、stalled は次の evaluate が回復する）ので、残っていても完了とみなす。`publish_state` では判定しない（`check_state.py` は `publish_prs` が空でない限り `idle` を返さない）。`pages_build.conclusion` が `success` でなければ、上の段落のとおり直すか revert する。

`post_in_main` は `_posts/{YYYY-MM-DD}-news.md`（デフォルトプロファイル）だけを見るので、`--profile {name}` 単体で走ったときは false のままになる。そのときは自分が作ったファイルが main に入ったかを直接見る:

```bash
git fetch origin main -q && git cat-file -e origin/main:_posts/{YYYY-MM-DD}-news-{name}.md
```

「完了条件」を満たしたら、PR の URL と公開された記事の URL をユーザーに報告する。

### 7. 元のブランチに戻る

ステップ 3 で確認したブランチに戻る。

### 8. 振り返りと改善

Skill ツールで `reflect-and-improve` を実行する。作成された改善 PR は ready 化する（`gh api -X POST repos/{owner}/{repo}/pulls/{n}/ccr/ready_for_review`（`gh pr ready` は GraphQL なので 403。根拠は `.claude/notes/develop-issue.md` の「GraphQL は 403」の項）。次の review-and-merge のレビュー対象になる）。

## 完了条件

無人で走る前提のステージなので、途中で止まっても誰も気づかない。次の3つが揃うまで終わらせない（ステップ6の `check_state.py` がそのまま判定になる）:

- **この run が作った投稿が main に入っている** — 引数なし / `--all-profiles` なら `check_state.py` の `post_in_main` が true。`--profile {name}` 単体なら `_posts/{YYYY-MM-DD}-news-{name}.md` が `origin/main` に在ること（`post_in_main` はデフォルトプロファイルのファイルしか見ないので false のままになる）
- `publish_prs` に自分が作った PR が残っていない（過去の `pages/` PR は上の判定どおり残っていてよい）
- `pages_build.conclusion` が `success`（サイトに反映済み）

どれかが揃わないまま続けられなくなったときは、何がどこまで進んだかを `pages/` の PR にコメントで残して終える（止まったこと自体は次のステージが `publish_state` で機械検知するので、残すのは人が読む経緯でよい）。
