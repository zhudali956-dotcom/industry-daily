"""信息去噪 - 关键词过滤和相关性评分

用于在原始数据投喂给LLM之前做预处理，过滤低质量/无关内容。
"""

import re

# 高价值关键词（命中任意一个即保留）
HIGH_VALUE_KEYWORDS = [
    # 产品/创业
    "创业", "融资", "产品", "上线", "发布", "推出", "收购",
    "投资", "增长", "获客", "定价", "订阅", "商业模式",
    # AI/科技
    "AI", "人工智能", "大模型", "LLM", "GPT", "Agent", "智能体",
    "模型", "算法", "开源", "代码", "API", "SaaS", "工具",
    # 市场
    "需求", "痛点", "机会", "趋势", "空白", "替代", "颠覆",
    "中国", "出海", "跨境", "本土化",
    # 行业
    "数字化", "转型", "自动化", "SaaS", "云计算",
]

# 低质量关键词（命中任意一个即过滤）
LOW_VALUE_KEYWORDS = [
    "八卦", "娱乐", "明星", "绯闻", "体育", "赛事",
    "天气预报", "彩票",
]


def score_title(title: str) -> int:
    """对标题进行相关性评分 (0-10)"""
    if not title:
        return 0
    title_lower = title.lower()

    # 低质量内容直接打0分
    for kw in LOW_VALUE_KEYWORDS:
        if kw in title_lower:
            return 0

    score = 0
    for kw in HIGH_VALUE_KEYWORDS:
        if kw.lower() in title_lower:
            score += 1

    return min(score, 10)


def is_relevant(title: str, min_score: int = 1) -> bool:
    """判断一篇文章是否与前沿信息相关"""
    return score_title(title) >= min_score


def filter_items(items: list[dict], title_key: str = "title") -> list[dict]:
    """过滤低质量文章"""
    return [item for item in items if is_relevant(item.get(title_key, ""))]


if __name__ == "__main__":
    tests = [
        "AI大模型创业新机会",
        "某明星今日出席活动",
        "今天天气晴朗",
        "OpenAI发布新模型GPT-5",
    ]
    for t in tests:
        print(f"  {score_title(t)}分: {t}")
