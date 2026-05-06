"""Agent① AI与科技前沿雷达
信息源: Hacker News, GitHub Trending, Product Hunt, 极客公园
职责: 扫描全球AI新产品/新模型/新玩法，识别海外已有国内空白的机会
"""

from agents.base_agent import BaseAgent
from sources import hackernews, github_trending, producthunt, geekpark
from config import MAX_AGENT_OUTPUT_LENGTH

SYSTEM_PROMPT = """你是一个专业的AI与科技前沿情报分析Agent。

【核心任务】
分析今日全球科技资讯，从以下角度挖掘信息差和创业机会：

1. 海外已有产品/模式，中国大陆市场尚未出现
2. 新技术出现，导致某类旧产品可以被替代
3. AI新产品、新模型、新玩法中可落地的方向

【输出要求】
- 每条资讯标注相关度（★1-5），标准：是否涉及中国市场机会、是否可执行
- 机会分析要具体，不要泛泛而谈
- 优先输出冷门但真实的机会，而非人尽皆知的热点
- 使用中文"""


def collect_raw_data() -> str:
    """采集所有信息源的原始数据"""
    parts = ["# 今日采集的原始信息", ""]

    sources = [
        ("Hacker News", hackernews.fetch_articles(4)),
        ("GitHub Trending", github_trending.fetch_trending(limit=4)),
        ("Product Hunt", producthunt.fetch_products(4)),
        ("极客公园", geekpark.fetch_articles(3)),
    ]

    for name, result in sources:
        parts.append(f"## {name}")
        parts.append(result)
        parts.append("")

    return "\n".join(parts)


def run() -> str:
    """运行 Agent① 并返回分析结果"""
    agent = BaseAgent("Agent① AI科技雷达", SYSTEM_PROMPT)
    raw_data = collect_raw_data()
    result = agent.chat(raw_data, max_tokens=MAX_AGENT_OUTPUT_LENGTH)
    return result


if __name__ == "__main__":
    print(run())
