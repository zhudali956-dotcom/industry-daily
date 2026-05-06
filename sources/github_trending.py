"""GitHub Trending - 获取今日热门仓库"""

import requests
from bs4 import BeautifulSoup

TRENDING_URL = "https://github.com/trending"


def fetch_trending(language="", since="daily", limit=5):
    """获取 GitHub Trending 仓库列表"""
    url = TRENDING_URL
    if language:
        url += f"/{language}"
    params = {"since": since}

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) "
                       "Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml"
    }

    resp = requests.get(url, params=params, headers=headers, timeout=15)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "lxml")
    articles = soup.select("article.Box-row")
    repos = []

    for article in articles[:limit]:
        h = article.select_one("h2 a")
        if not h:
            continue
        full_name = h.get("href", "").strip("/")

        desc_el = article.select_one("p")
        description = desc_el.text.strip() if desc_el else ""

        # 获取星标和语言
        stars = ""
        lang = ""
        spans = article.select("span.d-inline-block")
        for span in spans:
            text = span.text.strip()
            if text.endswith("stars"):
                stars = text
                break

        lang_el = article.select_one("[itemprop='programmingLanguage']")
        if lang_el:
            lang = lang_el.text.strip()

        repos.append({
            "name": full_name,
            "url": f"https://github.com/{full_name}",
            "description": description,
            "stars": stars,
            "language": lang
        })

    lines = [f"📌 GitHub Trending（{len(repos)}个仓库）", "---"]
    for r in repos:
        lang_tag = f" [{r['language']}]" if r["language"] else ""
        desc = f" - {r['description'][:80]}" if r["description"] else ""
        lines.append(f"- [{r['name']}]({r['url']}){lang_tag} ⭐{r['stars']}{desc}")

    return "\n".join(lines)


if __name__ == "__main__":
    print(fetch_trending())
