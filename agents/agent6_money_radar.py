"""Agent⑥ 赚钱机会雷达
信息源: Amazon畅销榜, Reddit搞钱版块, Product Hunt, V2EX
职责: 直接挖掘"钱在哪"——电商选品、副业模式、服务变现、跨境机会
"""

from agents.base_agent import BaseAgent
from sources import amazon_bestsellers, reddit_money, producthunt, v2ex
from config import MAX_AGENT_OUTPUT_LENGTH

SYSTEM_PROMPT = """你是一个赚钱机会分析Agent。

【核心任务】
分析今日"钱在哪"的信号，挖掘可以直接变现的机会：

1. 电商选品：Amazon什么品类在爆——是否可以做同款/平替/改进版出海
2. 副业模式：Reddit上真实的赚外快案例——哪些模式在国内也能复制
3. 服务变现：什么技能有人愿意付钱——做这个服务能收多少钱
4. 跨境机会：海外什么产品火但国内还没人做——信息差套利
5. 工具需求：人们在找什么工具/软件来解决什么问题

【输出要求】
- 每条分析标注相关度（★1-5），标准：变现路径是否清晰、启动成本是否低
- 优先推荐"今天就能开始做"的机会，而非需要大资本的方向
- 给出大概的收入预期范围
- 使用中文"""


def collect_raw_data() -> str:
    parts = ["# 今日赚钱机会信号", ""]
    sources = [
        ("Amazon畅销榜", amazon_bestsellers.fetch_bestsellers(8)),
        ("Reddit搞钱版块", reddit_money.fetch(6)),
        ("Product Hunt", producthunt.fetch_products(4)),
        ("V2EX", v2ex.fetch(3)),
    ]
    for name, result in sources:
        parts.append(f"## {name}")
        parts.append(result)
        parts.append("")
    return "\n".join(parts)


def run() -> str:
    agent = BaseAgent("Agent⑥ 赚钱机会雷达", SYSTEM_PROMPT)
    return agent.chat(collect_raw_data(), max_tokens=MAX_AGENT_OUTPUT_LENGTH)


if __name__ == "__main__":
    print(run())
