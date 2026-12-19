from feed_config import FeedConfig, DC_CREATOR, CATEGORIES
from fetch_article_context import USER_AGENT

# Cloudflare が urllib 既定の UA を 403 で弾くため、BROWSER_UA でなく製品名と連絡先を名乗る UA で取る
FEEDS = [
    FeedConfig("anthropic", "claude.dev",
               "https://claude.dev/rss.xml", "rss2", 720,
               user_agent=USER_AGENT, meta_rules=[DC_CREATOR, CATEGORIES]),
    FeedConfig("anthropic", "changelog",
               "https://claude.com/changelog/rss.xml", "rss2", 720,
               user_agent=USER_AGENT),
]
