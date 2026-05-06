"""极客公园 (geekpark.net) - 获取最新科技与创新资讯"""

import requests
import re
from bs4 import BeautifulSoup

RSS_URL = "https://www.geekpark.net/rss"
API_URL = "https://www.geekpark.net/api/v2/articles?limit={}"


def fetch_rss(limit=5):
    """通过RSS获取极客公园文章"""
    import feedparser
    feed = feedparser.parse(RSS_URL)
    entries = feed.entries[:limit]

    lines = [f"📌 极客公园RSS（{len(entries)}条）", "---"]
    for e in entries:
        title = e.get("title", "")
        link = e.get("link", "")
        summary = re.sub(r"<[^>]+>", "", e.get("summary", "")).strip()[:120]
        lines.append(f"- [{title}]({link})")
        if summary:
            lines.append(f"  {summary}")
    return "\n".join(lines)


def fetch_api(limit=5):
    """通过API获取极客公园文章（备选）"""
    headers = {"User-Agent": "Mozilla/5.0"}
    resp = requests.get(API_URL.format(limit), headers=headers, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    articles = data.get("data", [])[:limit]

    lines = [f"📌 极客公园最新（{len(articles)}条）", "---"]
    for a in articles:
        title = a.get("title", "")
        url = f"https://www.geekpark.net/news/{a.get('id')}"
        summary = a.get("description", "")[:120]
        lines.append(f"- [{title}]({url})")
        if summary:
            lines.append(f"  {summary}")
    return "\n".join(lines)


def fetch_articles(limit=5):
    """主入口：优先RSS，失败则尝试API"""
    try:
        result = fetch_rss(limit)
        if "0条" not in result.split("\n")[0]:
            return result
    except Exception:
        pass
    try:
        return fetch_api(limit)
    except Exception as e:
        return f"⚠️ 极客公园获取失败: {e}"


if __name__ == "__main__":
    print(fetch_articles())
