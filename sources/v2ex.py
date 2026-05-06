"""V2EX - 获取热门和技术讨论"""

import requests

API_HOT = "https://www.v2ex.com/api/topics/hot.json"
API_LATEST = "https://www.v2ex.com/api/topics/latest.json"


def fetch_hot(limit=5):
    """获取 V2EX 热门话题"""
    resp = requests.get(API_HOT, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
    resp.raise_for_status()
    topics = resp.json()[:limit]

    lines = [f"📌 V2EX 热门讨论（{len(topics)}条）", "---"]
    for t in topics:
        title = t.get("title", "")
        node = t.get("node", {}).get("title", "")
        replies = t.get("replies", 0)
        url = f"https://www.v2ex.com/t/{t.get('id')}"
        lines.append(f"- [{title}]({url})  [{node}] 💬{replies}")

    return "\n".join(lines)


def fetch_latest(limit=5):
    """获取 V2EX 最新讨论"""
    resp = requests.get(API_LATEST, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
    resp.raise_for_status()
    topics = resp.json()[:limit]

    lines = [f"📌 V2EX 最新（{len(topics)}条）", "---"]
    for t in topics:
        title = t.get("title", "")
        node = t.get("node", {}).get("title", "")
        url = f"https://www.v2ex.com/t/{t.get('id')}"
        lines.append(f"- [{title}]({url})  [{node}]")

    return "\n".join(lines)


def fetch(limit=5):
    """主入口：获取热门+最新讨论"""
    parts = []
    try:
        parts.append(fetch_hot(limit))
    except Exception as e:
        parts.append(f"⚠️ V2EX热门获取失败: {e}")
    parts.append("")
    try:
        parts.append(fetch_latest(limit))
    except Exception as e:
        parts.append(f"⚠️ V2EX最新获取失败: {e}")
    return "\n".join(parts)


if __name__ == "__main__":
    print(fetch())
