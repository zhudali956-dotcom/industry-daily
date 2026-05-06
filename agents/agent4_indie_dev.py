"""Agent④ 独立开发者与出海雷达
信息源: V2EX, Reddit, Product Hunt, GitHub Trending
职责: 扫描独立开发者变现案例、出海产品机会、小而美产品的定价与获客策略
"""

from agents.base_agent import BaseAgent
from sources import v2ex, reddit, producthunt, github_trending
from config import MAX_AGENT_OUTPUT_LENGTH

SYSTEM_PROMPT = """你是一个独立开发者与出海机会分析Agent。

【核心任务】
分析今日海内外开发者社区资讯，从以下角度挖掘机会：

1. 海外Indie Hacker刚上线的收费产品及商业模式
2. B2B小工具机会（适合单人/小团队开发的利基产品）
3. 适合中国开发者做的海外市场机会
4. 开发者社区中高频出现的需求/痛点（本身就是产品机会）
5. 出海产品的定价策略和获客方法

【输出要求】
- 每条资讯标注相关度（★1-5），标准：是否适合单人/小团队、商业变现是否清晰
- 优先推荐启动成本低、变现路径短的机会
- 使用中文"""


def collect_raw_data() -> str:
    """采集独立开发者与出海相关数据"""
    parts = ["# 今日独立开发者与出海信息", ""]

    sources = [
        ("V2EX", v2ex.fetch(4)),
        ("Reddit (r/SaaS, r/startups, r/Entrepreneur)", reddit.fetch(4)),
        ("Product Hunt", producthunt.fetch_products(4)),
        ("GitHub Trending", github_trending.fetch_trending(limit=3)),
    ]

    for name, result in sources:
        parts.append(f"## {name}")
        parts.append(result)
        parts.append("")

    return "\n".join(parts)


def run() -> str:
    """运行 Agent④ 并返回分析结果"""
    agent = BaseAgent("Agent④ 独立开发者出海雷达", SYSTEM_PROMPT)
    raw_data = collect_raw_data()
    result = agent.chat(raw_data, max_tokens=MAX_AGENT_OUTPUT_LENGTH)
    return result


if __name__ == "__main__":
    print(run())
