# Anthropic

- **ソースID**: anthropic
- **TTL**: 12時間
- **説明**: Claude を開発する Anthropic の公式発信。開発者ブログ（claude.dev）と Claude 製品の changelog（claude.com）

## 仕様リンク

- https://claude.dev/
- https://claude.com/changelog

## カテゴリとフィードURL

| カテゴリ | フィードURL | 含まれるトピック |
|---------|-----------|----------------|
| claude.dev | `https://claude.dev/rss.xml` | Anthropic の開発者による記事。Claude Code チームの開発手法、エージェント設計、モデルの選び方 |
| changelog | `https://claude.com/changelog/rss.xml` | Claude 全製品の更新。新機能、ベータ・一般提供、モデルの提供終了、組織向けの管理機能 |

## フィード形式と取得上の注意

- どちらも RSS 2.0。認証不要
- **User-Agent ヘッダが必須**。urllib 既定の UA は Cloudflare に 403 で弾かれる（実測 2026-12-11）。記事ページ取得（`fetch_article_context.py`）と同じ、製品名と連絡先を名乗る UA で取る
- claude.dev は `description` に1文の概要、`dc:creator` に著者、`category` に記事の分類（Playbooks 等）が入る。更新は週1〜2本だが、フィードには数か月分（2026-12 時点で 23 本、4月以降）が載る
- changelog は `title`・`link`・`pubDate` だけで `description` が無い。1日2〜3件と多く、Enterprise の管理機能など個人の読者に関係の薄い更新も混ざる
- 記事ドメインは claude.dev だけにする。claude.com には日本語版のページ（`/ja/…`）があり、記事ドメインに入れると日本語版も英語と判定されるため、`references/link-languages.md` の一覧で英語として扱う（changelog の項目もこれで英語になる）
- anthropic.com の news・research・engineering は RSS が無いため、このソースでは取らない

## フィールドマッピング

| ソースのフィールド | キャッシュのフィールド | 備考 |
|---|---|---|
| `title` | title | |
| `link` | url | |
| `description` | description | claude.dev のみ。changelog は空 |
| `pubDate` | published_at | RFC 2822形式 |
| `dc:creator` | meta.author | claude.dev のみ |
| `category` | meta.categories | claude.dev のみ |

## 表示名

`Anthropic`

## 読者向け属性

記事リストで読者に事前提示する情報。リンクを開く前に「読めるかどうか」が分かるようにする。

- **リンク先の言語**: 英語
- **購読**: 無料
- **補足**: changelog の記事は claude.com にある
- **記事ドメイン**: claude.dev

## 利用条件

- **AI利用**: 可（要約への規定なし。Consumer Terms が禁じるのは AI の開発・学習への利用）
- **商用利用（課金）**: 要判断（claude.dev は出典付きのリンク共有と短い引用だけを許し、複製・再公開・販売は書面許可制。claude.com は Consumer Terms が明示の許可の無い自動アクセスを禁じ、公開 RSS が許可に当たるか不明確）
- **広告掲載での利用**: 要判断（同上）
- **義務**: 出典の明示（claude.dev で引用が許される条件）
- **制約**: claude.com は Consumer Terms が明示の許可の無い自動アクセスを禁じ、公開 RSS が許可に当たるかは要判断（非商用の取得にも掛かる）。Anthropic が推薦しているように見せない（claude.dev 規約）。Anthropic・Claude の名称とロゴを自サービスの名前に使わない（商標）。robots.txt は両サイトとも全許可。changelog のフィード URL（`/changelog/rss.xml`）だけ応答ヘッダに `X-Robots-Tag: noindex, nofollow` が付く（検索エンジン向けの索引拒否で、取得・リンクの制限ではない。記事ページと一覧ページには付かない。実測 2026-12-27）
- **根拠**: https://claude.dev/terms/ （2026-09-18 版）、https://www.anthropic.com/legal/consumer-terms （2025-10-08 施行。claude.com のフッタから参照）（確認日 2026-12-11、再確認 2026-12-27: 両規約とも版・文言に変更なし）

## 実装

[`feed_sources/anthropic.py`](../../scripts/feed_sources/anthropic.py)
