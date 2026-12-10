#!/usr/bin/env python3
"""feed_sources/ の取得定義と references/sources/ のソース定義の対応、ソース個別のパースの検証。"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import commercial_filter
from feed_parsers import parse_rss2
from feed_sources import collect_feeds


def feed_of(source_id, category):
    for feed in collect_feeds():
        if feed.source_id == source_id and feed.category == category:
            return feed
    raise AssertionError(f"{source_id}/{category} の取得定義がありません")


class TestEverySourceHasDefinition(unittest.TestCase):
    def test_commercial_value_is_readable(self):
        # 読めないと --paid の判定でそのソースが黙って消える
        for source_id in sorted({f.source_id for f in collect_feeds()}):
            with self.subTest(source_id=source_id):
                self.assertIsNotNone(commercial_filter.read_value(source_id))


CLAUDE_DEV_RSS = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
<title>claude.dev Blog</title>
<item>
<title>How the Claude Code team does code review</title>
<link>https://claude.dev/blog/solving-code-review-at-anthropic/</link>
<description>Claude writes about 90 percent of the code for Claude Code.</description>
<pubDate>Thu, 15 Oct 2026 12:00:00 GMT</pubDate>
</item>
</channel>
</rss>
"""

# claude.com の changelog はタイトルだけで description が無い
CLAUDE_CHANGELOG_RSS = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>Claude changelog</title>
    <item>
      <title>Explore is now in beta</title>
      <link>https://claude.com/changelog/explore-is-now-in-beta</link>
      <guid>https://claude.com/changelog/explore-is-now-in-beta</guid>
      <pubDate>Wed, 09 Dec 2026 18:01:03 GMT</pubDate>
    </item>
  </channel>
</rss>
"""


class TestAnthropicFeeds(unittest.TestCase):
    def test_identifies_itself(self):
        # urllib 既定の UA は Cloudflare に 403 で弾かれる
        for category in ("claude.dev", "changelog"):
            with self.subTest(category=category):
                self.assertIn("ha1f-news", feed_of("anthropic", category).user_agent or "")

    def test_claude_dev_blog(self):
        items = parse_rss2(CLAUDE_DEV_RSS, feed_of("anthropic", "claude.dev"))
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["title"], "How the Claude Code team does code review")
        self.assertEqual(items[0]["url"], "https://claude.dev/blog/solving-code-review-at-anthropic/")
        self.assertIn("90 percent", items[0]["description"])
        self.assertEqual(items[0]["published_at"], "2026-10-15T21:00:00+09:00")

    def test_changelog_without_description(self):
        items = parse_rss2(CLAUDE_CHANGELOG_RSS, feed_of("anthropic", "changelog"))
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["title"], "Explore is now in beta")
        self.assertEqual(items[0]["url"], "https://claude.com/changelog/explore-is-now-in-beta")
        self.assertEqual(items[0]["description"], "")
        self.assertEqual(items[0]["published_at"], "2026-12-10T03:01:03+09:00")


if __name__ == "__main__":
    unittest.main()
