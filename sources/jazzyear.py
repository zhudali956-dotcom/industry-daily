"""甲子光年 (jazzyear.com) - 科技产业与行业数字化资讯"""

import requests
from bs4 import BeautifulSoup
import re

BASE_URL = "https://www.jazzyear.com"


def fetch_articles(limit=5):
    """获取甲子光年最新文章列表"""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) "
                       "Chrome/120.0.0.0 Safari/537.36"
    }
    resp = requests.get(BASE_URL, headers=headers, timeout=10)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "lxml")
    articles = []
    seen = set()

    for a in soup.select("a[href]"):
        href = a.get("href", "")
        text = a.text.strip()
        if not text or len(text) < 10:
            continue
        # 只取文章链接
        if "/article_info" not in href and "/article" not in href:
            continue
        if text in seen:
            continue
        seen.add(text)

        full_url = href if href.startswith("http") else BASE_URL + href
        articles.append((text, full_url))

        if len(articles) >= limit:
            break

    lines = [f"📌 甲子光年（{len(articles)}篇）", "---"]
    for title, url in articles:
        # 清理多行标题
        clean = re.sub(r"\s+", " ", title).strip()
        lines.append(f"- [{clean}]({url})")

    return "\n".join(lines)


if __name__ == "__main__":
    print(fetch_articles())
