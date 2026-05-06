"""36氪融资快讯 - 投融资动态（含降级处理）"""

import requests

API_URL = "https://36kr.com/api/newsflash"


def _fetch(params: dict, limit: int) -> str | None:
    """通用快讯获取，含反爬检测"""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) "
                       "Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://36kr.com/"
    }
    try:
        resp = requests.get(API_URL, params=params, headers=headers, timeout=10)
        if "html" in resp.headers.get("Content-Type", ""):
            return None  # 触发反爬
        data = resp.json()
        items = data.get("data", {}).get("items", [])[:limit]
        if not items:
            return None
        return items
    except Exception:
        return None


def fetch_invest(limit=5):
    """获取投融资相关快讯"""
    items = _fetch({"page": 1, "per_page": limit * 2, "type": "invest"}, limit)
    if not items:
        return "📌 投融资快讯：暂时无法获取"

    lines = [f"📌 投融资快讯（{len(items)}条）", "---"]
    for item in items:
        title = item.get("title", "").strip()
        content = (item.get("description") or item.get("content") or "").strip()
        text = f"{title}：{content}" if title and content else (title or content)
        text = text.replace("<em>", "").replace("</em>", "")
        lines.append(f"- {text[:150]}")
    return "\n".join(lines)


def fetch_newsflash(limit=5):
    """获取普通快讯"""
    items = _fetch({"page": 1, "per_page": limit}, limit)
    if not items:
        return "📌 36氪快讯：暂时无法获取"

    lines = [f"📌 36氪快讯（{len(items)}条）", "---"]
    for item in items:
        title = item.get("title", "").strip()
        content = (item.get("description") or item.get("content") or "").strip()
        text = f"{title}：{content}" if title and content else (title or content)
        text = text.replace("<em>", "").replace("</em>", "")
        lines.append(f"- {text[:150]}")
    return "\n".join(lines)


if __name__ == "__main__":
    print("=== 融资 === ", fetch_invest(3)[:100])
    print("\n=== 快讯 === ", fetch_newsflash(3)[:100])
