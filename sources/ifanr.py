"""爱范儿 (ifanr.com) - 获取最新科技商业资讯"""

import feedparser
import re

RSS_URL = "https://www.ifanr.com/feed"


def clean_html(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text).strip()[:120]


def fetch_articles(limit=5):
    """获取爱范儿最新文章"""
    feed = feedparser.parse(RSS_URL)
    entries = feed.entries[:limit]

    lines = [f"📌 爱范儿最新（{len(entries)}条）", "---"]
    for e in entries:
        title = e.get("title", "")
        link = e.get("link", "")
        summary = clean_html(e.get("summary", ""))
        lines.append(f"- [{title}]({link})")
        if summary:
            lines.append(f"  {summary}")

    return "\n".join(lines)


if __name__ == "__main__":
    print(fetch_articles())
