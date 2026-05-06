"""Hacker News 信息源 - 获取热门和最新文章"""

import requests

HN_TOP_URL = "https://hacker-news.firebaseio.com/v0/topstories.json"
HN_NEW_URL = "https://hacker-news.firebaseio.com/v0/newstories.json"
HN_ITEM_URL = "https://hacker-news.firebaseio.com/v0/item/{}.json"


def fetch_top_stories(limit=10):
    """获取当前热门文章列表，返回文章ID列表"""
    resp = requests.get(HN_TOP_URL, timeout=10)
    resp.raise_for_status()
    return resp.json()[:limit]


def fetch_item(item_id):
    """获取单篇文章详情"""
    resp = requests.get(HN_ITEM_URL.format(item_id), timeout=10)
    resp.raise_for_status()
    return resp.json()


def fetch_articles(limit=5):
    """获取今日 HN 热门文章（含内容），返回格式化文本"""
    story_ids = fetch_top_stories(limit + 10)
    articles = []

    for sid in story_ids:
        if len(articles) >= limit:
            break
        try:
            item = fetch_item(sid)
            if not item or item.get("type") != "story" or not item.get("title"):
                continue
            if item.get("dead") or item.get("deleted"):
                continue
            articles.append(item)
        except Exception:
            continue

    lines = [f"📌 Hacker News 热门文章（{len(articles)}条）", "---"]
    for a in articles:
        title = a.get("title", "")
        url = a.get("url", f"https://news.ycombinator.com/item?id={a.get('id')}")
        score = a.get("score", 0)
        by = a.get("by", "unknown")
        lines.append(f"- [{title}]({url})  (↑{score} by {by})")

    return "\n".join(lines)


if __name__ == "__main__":
    print(fetch_articles())
