"""Amazon 畅销榜 - 直接看出海选品机会"""

import requests
from bs4 import BeautifulSoup
import re

URL = "https://www.amazon.com/gp/bestsellers/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                   "AppleWebKit/537.36 (KHTML, like Gecko) "
                   "Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}


def fetch_bestsellers(limit=8):
    """获取Amazon畅销榜Top商品"""
    resp = requests.get(URL, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")

    products = []
    cards = soup.select("[data-asin]") or soup.select(".p13n-grid-content, .zg-grid-general-faceout")

    for card in cards[:limit]:
        text = card.get_text(strip=True)
        if not text:
            continue

        # 提取排名
        rank_match = re.search(r"#(\d+)", text)
        rank = rank_match.group(1) if rank_match else "?"

        # 提取标题（通常是排名后的内容，到价格前）
        title = ""
        price = ""

        # 尝试多种提取方式
        title_el = card.select_one(".p13n-sc-truncate, .zg-text-div, a[title]")
        if title_el:
            title = title_el.get_text(strip=True)

        price_el = card.select_one(".a-price-whole, .p13n-sc-price, .a-price")
        if price_el:
            # a-price可能包含多个子元素
            whole = price_el.select_one(".a-price-whole")
            fraction = price_el.select_one(".a-price-fraction")
            if whole:
                price = f"${whole.get_text(strip=True)}"
                if fraction:
                    price += fraction.get_text(strip=True)

        if not title:
            # fallback: 取完整文本中排名后的第一部分
            parts = re.split(r"#\d+", text, maxsplit=1)
            if len(parts) > 1:
                title = parts[1].split("JPY")[0].split("$")[0].strip()[:80]

        rating = card.select_one(".a-icon-alt")
        rating_text = rating.get_text(strip=True) if rating else ""

        rating_stars = rating_text.split("颗")[0].split("星")[0].strip() if rating_text else "?"

        products.append({
            "rank": rank,
            "title": title or text[:60],
            "price": price,
            "rating": rating_stars,
        })

    lines = [f"📌 Amazon畅销榜（{len(products)}个）", "---"]
    for p in products:
        lines.append(
            f"- #{p['rank']} {p['title'][:70]}  "
            f"({p['price']} ★{p['rating']})"
        )

    return "\n".join(lines)


if __name__ == "__main__":
    print(fetch_bestsellers())
