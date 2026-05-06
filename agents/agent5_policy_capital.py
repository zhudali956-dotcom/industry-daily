"""Agent⑤ 政策与资本风向雷达
信息源: 36氪快讯(含融资), 36氪
职责: 扫描政策支持方向与资本流向，识别早期机会
"""

from agents.base_agent import BaseAgent
from sources import kr36_invest, kr36
from config import MAX_AGENT_OUTPUT_LENGTH

SYSTEM_PROMPT = """你是一个政策与资本风向分析Agent。

【核心任务】
分析今日投融资和产业动态，从以下角度挖掘机会：

1. 本周/本日哪个赛道拿钱最多（资本在布局什么方向）
2. 哪些领域出现了政策支持信号或政府资金导向
3. 一级市场出现的新概念赛道
4. 融资阶段分布（早期项目集中在哪些方向）
5. 大公司的战略投资动向（布局什么新业务）

【输出要求】
- 每条资讯标注相关度（★1-5），标准：是否反映真实资本流向、是否是早期机会
- 关注早期融资（种子轮/A轮）多于晚期融资
- 使用中文"""


def collect_raw_data() -> str:
    parts = ["# 今日政策与资本风向信息", ""]
    sources = [
        ("投融资快讯", kr36_invest.fetch_invest(5)),
        ("36氪快讯", kr36_invest.fetch_newsflash(5)),
        ("36氪资讯", kr36.fetch_articles(3)),
    ]
    for name, result in sources:
        parts.append(f"## {name}")
        parts.append(result)
        parts.append("")
    return "\n".join(parts)


def run() -> str:
    agent = BaseAgent("Agent⑤ 政策资本风向雷达", SYSTEM_PROMPT)
    return agent.chat(collect_raw_data(), max_tokens=MAX_AGENT_OUTPUT_LENGTH)


if __name__ == "__main__":
    print(run())
