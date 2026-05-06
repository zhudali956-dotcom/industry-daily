"""Product Hunt - 获取每日热门产品"""

import feedparser

RSS_URL = "https://www.producthunt.com/feed?category=tech"


def fetch_products(limit=5):
    """获取 Product Hunt 今日热门产品"""
    feed = feedparser.parse(RSS_URL)
    entries = feed.entries[:limit]

    lines = [f"📌 Product Hunt 今日热门（{len(entries)}个）", "---"]
    for e in entries:
        title = e.get("title", "")
        link = e.get("link", "")
        summary = e.get("summary", "")[:120]
        lines.append(f"- [{title}]({link})")
        if summary:
            lines.append(f"  {summary}")

    return "\n".join(lines)


if __name__ == "__main__":
    print(fetch_products())
