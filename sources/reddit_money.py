"""Reddit 搞钱/副业版块 - 直接看赚钱案例和思路"""

import feedparser

SUBREDDITS = {
    "beermoney": "https://www.reddit.com/r/beermoney/.rss",
    "sidehustle": "https://www.reddit.com/r/sidehustle/.rss",
    "passive_income": "https://www.reddit.com/r/passive_income/.rss",
    "Entrepreneur": "https://www.reddit.com/r/Entrepreneur/.rss",
}


def fetch(limit=6):
    """获取多个搞钱版块的热门帖子"""
    sections = []

    for name, url in SUBREDDITS.items():
        try:
            feed = feedparser.parse(url)
            entries = feed.entries[:max(2, limit // 4)]

            lines = [f"📌 Reddit r/{name}（{len(entries)}条）"]
            for e in entries:
                title = e.get("title", "").strip()
                link = e.get("link", "")

                # 清理标题
                for tag in ["[Meta]", "[Discussion]", "[Question]", "[Tip]", "[Update]"]:
                    title = title.replace(tag, "").strip()

                # 如果包含平台名或金额，说明是真实的赚钱案例
                has_money_signal = any(kw in title.lower() for kw in [
                    "$", "paid", "earn", "income", "profit", "side hustl",
                    "passive", "commission", "referral", "survey", "gig",
                    "freelance", "remote", "dollar", "affiliate",
                ])
                prefix = "💰" if has_money_signal else "  "

                lines.append(f"{prefix} [{title[:90]}]({link})")

            sections.append("\n".join(lines))
        except Exception as e:
            sections.append(f"⚠️ r/{name}: {e}")

    return "\n\n".join(sections)


if __name__ == "__main__":
    print(fetch())
