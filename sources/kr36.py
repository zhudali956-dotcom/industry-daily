"""36氪 - 获取最新科技和商业资讯（含降级处理）"""

import re
import feedparser
import requests

RSS_URL = "https://36kr.com/feed"
API_URL = "https://36kr.com/api/newsflash"


def clean_html(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text).strip()[:120]


def fetch_rss(limit=5):
    """通过RSS获取36氪最新文章"""
    try:
        feed = feedparser.parse(RSS_URL)
        entries = feed.entries[:limit]
        if not entries:
            return None
        lines = [f"📌 36氪最新资讯（{len(entries)}条）", "---"]
        for e in entries:
            title = e.get("title", "")
            link = e.get("link", "")
            summary = clean_html(e.get("summary", ""))
            lines.append(f"- [{title}]({link})")
            if summary:
                lines.append(f"  {summary}")
        return "\n".join(lines)
    except Exception:
        return None


def fetch_newsflash(limit=5):
    """通过API获取36氪快讯（含反爬检测）"""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                           "AppleWebKit/537.36 (KHTML, like Gecko) "
                           "Chrome/120.0.0.0 Safari/537.36",
            "Referer": "https://36kr.com/"
        }
        resp = requests.get(f"{API_URL}?page=1&per_page={limit}",
                            headers=headers, timeout=10)
        if "html" in resp.headers.get("Content-Type", ""):
            return None  # 触发了反爬
        data = resp.json()
        items = data.get("data", {}).get("items", [])
        if not items:
            return None
        lines = [f"📌 36氪快讯（{len(items)}条）", "---"]
        for item in items:
            title = item.get("title", "").strip()
            content = (item.get("description") or "").strip()
            text = f"{title}：{content}" if title and content else (title or content)
            text = text.replace("<em>", "").replace("</em>", "")
            lines.append(f"- {text[:150]}")
        return "\n".join(lines)
    except Exception:
        return None


def fetch_articles(limit=5):
    """主入口：依次尝试RSS→API，全部失败则返回空"""
    result = fetch_rss(limit)
    if result:
        return result
    result = fetch_newsflash(limit)
    if result:
        return result
    return "📌 36氪：暂时无法获取（反爬拦截）"


if __name__ == "__main__":
    print(fetch_articles())
