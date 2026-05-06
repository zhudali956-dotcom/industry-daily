"""Fiverr 热门服务 - 看海外什么服务能变现"""

import requests
from bs4 import BeautifulSoup

URL = "https://www.fiverr.com/categories/trending"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                   "AppleWebKit/537.36 (KHTML, like Gecko) "
                   "Chrome/120.0.0.0 Safari/537.36",
}


def fetch_trending(limit=8):
    """获取Fiverr Trending热门服务"""
    resp = requests.get(URL, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")

    services = []

    # Trending services cards
    cards = soup.select("[data-service-id], .service-card, .gig-card-layout")
    if not cards:
        # fallback: 取分类列表
        cards = soup.select("a[href*='/categories/']")

    for card in cards[:limit]:
        title_el = card.select_one(".gig-title, .name, h2, h3, a[title]")
        title = (title_el or card).get_text(strip=True)

        price_el = card.select_one(".price, .starting-price, [class*='price']")
        price = price_el.get_text(strip=True) if price_el else ""

        link = ""
        if card.name == "a":
            link = card.get("href", "")
        else:
            link_el = card.select_one("a[href]")
            if link_el:
                link = link_el.get("href", "")

        if link and not link.startswith("http"):
            link = "https://www.fiverr.com" + link

        if title and len(title) > 5:
            services.append({
                "title": title[:80],
                "price": price[:30],
                "link": link,
            })

    if not services:
        # 直接从页面提取所有类别
        all_links = soup.select("a[href*='/categories/']")
        seen = set()
        for a in all_links:
            text = a.get_text(strip=True)
            if text and len(text) > 3 and text not in seen:
                seen.add(text)
                services.append({
                    "title": text[:60],
                    "price": "",
                    "link": "https://www.fiverr.com" + a.get("href", ""),
                })
                if len(services) >= limit:
                    break

    lines = [f"📌 Fiverr热门服务（{len(services)}个）", "---"]
    for s in services:
        price_part = f"  💰{s['price']}" if s['price'] else ""
        lines.append(f"- {s['title']}{price_part}")

    return "\n".join(lines)


if __name__ == "__main__":
    print(fetch_trending())
