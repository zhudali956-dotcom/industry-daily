"""雄安新区 — 多源数据采集器

真实数据来源（2026年5月验证可访问）:
  1. 雄安新区官方网站 https://www.xiongan.gov.cn/xaxw/zxyw.html
     — 官方要闻（政策发布、领导活动、重大项目进度）
  2. 雄安官网首页 https://www.xiongan.gov.cn/
     — 首页推荐（含跳转到新华网的深度报道）
  3. 搜狗新闻搜索 https://news.sogou.com/
     — 聚合全网雄安相关新闻（新华网/人民网/澎湃/新浪等媒体）
"""

import re
import requests

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36"
}
TIMEOUT = 15
XIONGAN_BASE = "https://www.xiongan.gov.cn"


# ────────── 源1: 雄安官网「重要要闻」 ──────────
# 直接访问: https://www.xiongan.gov.cn/xaxw/zxyw.html
# 结构: 页面内包含 ../2026xxxx/.../c.html 格式的链接列表
# 覆盖: 政策公告、政务活动、重大项目进度、领导动态

def fetch_official_news(limit=10) -> str:
    """抓取雄安官网→重要要闻 栏目

    返回示例:
      - [文润雄安 一城风华](https://www.xiongan.gov.cn/20260507/.../c.html)
      - [雄安新区启动区"15分钟志愿服务圈"初步形成](https://...)
    """
    try:
        url = f"{XIONGAN_BASE}/xaxw/zxyw.html"
        resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        resp.encoding = "utf-8"
        if resp.status_code != 200:
            return None

        # 提取文章链接 (相对路径 ../2026xxxx/.../c.html)
        pattern = r'href="(\.\./(\d{8}/[^"]+\.html))"[^>]*>([^<]+)</a>'
        matches = re.findall(pattern, resp.text)
        items = []
        for rel_path, date_str, title in matches:
            title = title.strip()
            if not title or len(title) < 5:
                continue
            full_url = XIONGAN_BASE + rel_path[2:]  # 去掉 ../
            items.append((title, full_url, date_str))

        if not items:
            return None

        lines = [f"📌 雄安官网要闻（{len(items)}条）", "---"]
        for title, url, _ in items[:limit]:
            lines.append(f"- [{title}]({url})")
        return "\n".join(lines)
    except Exception:
        return None


# ────────── 源2: 雄安官网首页推荐 ──────────
# 直接访问: https://www.xiongan.gov.cn/
# 结构: 首页展示最新重点文章链接（含跳转到 news.cn 的外部报道）

def fetch_homepage_news(limit=5) -> str:
    """抓取雄安官网首页推荐内容"""
    try:
        resp = requests.get(XIONGAN_BASE, headers=HEADERS, timeout=TIMEOUT)
        resp.encoding = "utf-8"
        if resp.status_code != 200:
            return None

        # 提取首页文章链接
        items = []
        # 先找内部文章链接 (相对路径)
        internal = re.findall(
            r'href="(\.\./(\d{8}/[^"]+\.html))"[^>]*>([^<]+)</a>',
            resp.text
        )
        for rel_path, date_str, title in internal:
            title = title.strip()
            if len(title) >= 6:
                full_url = XIONGAN_BASE + rel_path[2:]
                items.append((title, full_url))

        if not items:
            return None

        lines = [f"📌 雄安新区今日要闻（{len(items)}条）", "---"]
        for title, url in items[:limit]:
            lines.append(f"- [{title}]({url})")
        return "\n".join(lines)
    except Exception:
        return None


# ────────── 源3: 搜狗新闻搜索 ──────────
# URL: https://news.sogou.com/news?query=雄安新区
# 覆盖: 聚合新华网/人民网/央视/澎湃/新浪/河北日报等主流媒体

def fetch_sogou_news(limit=10) -> str:
    """通过搜狗新闻搜索获取雄安新区全网新闻报道"""
    try:
        url = "https://news.sogou.com/news"
        params = {"query": "雄安新区"}
        resp = requests.get(url, params=params, headers=HEADERS, timeout=TIMEOUT)
        resp.encoding = "utf-8"
        if resp.status_code != 200:
            return None

        # 搜狗搜索结果: <h3>...<a href="...">标题</a></h3>
        # 提取标题和链接
        pattern = r'<h3[^>]*>.*?<a[^>]*href="([^"]+)"[^>]*>([^<]+)</a>'
        matches = re.findall(pattern, resp.text, re.DOTALL)
        items = []
        seen = set()
        for link, title in matches:
            title = re.sub(r'<[^>]+>', '', title).strip()
            if not title or len(title) < 6:
                continue
            if title in seen:
                continue
            seen.add(title)
            # 搜狗链接需要URL解码
            if link.startswith("/"):
                link = "https://news.sogou.com" + link
            items.append((title, link))

        if not items:
            return None

        lines = [f"📌 全网雄安新闻（{len(items)}条）", "---"]
        for title, link in items[:limit]:
            lines.append(f"- [{title}]({link})")
        return "\n".join(lines)
    except Exception:
        return None


# ────────── 主入口 ──────────

def fetch_all() -> str:
    """运行所有数据源采集，返回合并后的原始数据"""
    parts = ["# 雄安新区今日信息采集", ""]

    sources = [
        ("雄安官网要闻", fetch_official_news()),
        ("雄安首页", fetch_homepage_news()),
        ("搜狗新闻聚合", fetch_sogou_news()),
    ]

    for name, result in sources:
        parts.append(f"## {name}")
        if result:
            parts.append(result)
        else:
            parts.append(f"⚠ {name}：暂时无法获取")
        parts.append("")

    return "\n".join(parts)


if __name__ == "__main__":
    print(fetch_all())
