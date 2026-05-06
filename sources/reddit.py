"""Reddit - 获取热门子版块讨论"""

import feedparser

SUBREDDITS = {
    "SaaS": "https://www.reddit.com/r/SaaS/.rss",
    "startups": "https://www.reddit.com/r/startups/.rss",
    "Entrepreneur": "https://www.reddit.com/r/Entrepreneur/.rss",
    "SideProject": "https://www.reddit.com/r/SideProject/.rss",
}


def fetch_subreddit(name, url, limit=3):
    """获取单个子版块的热门帖子"""
    feed = feedparser.parse(url)
    entries = feed.entries[:limit]
    lines = []
    for e in entries:
        title = e.get("title", "")
        link = e.get("link", "")
        # 清理标题中的标签
        clean_title = title.replace("[SaaS]", "").replace("[self]", "").strip()
        lines.append(f"- [{clean_title}]({link})")
    return lines


def fetch(limit=4):
    """获取多个 Reddit 子版块的热门讨论"""
    sections = []
    for name, url in SUBREDDITS.items():
        try:
            posts = fetch_subreddit(name, url, limit=max(1, limit // 2))
            if posts:
                sections.append(f"📌 Reddit r/{name}（{len(posts)}条）")
                sections.append("---")
                sections.extend(posts)
                sections.append("")
        except Exception as e:
            sections.append(f"⚠️ Reddit r/{name} 获取失败: {e}")
            sections.append("")

    return "\n".join(sections).strip()


if __name__ == "__main__":
    print(fetch())
