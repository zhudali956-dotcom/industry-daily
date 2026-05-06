"""Agent③ 传统行业数字化雷达
信息源: 甲子光年, 36氪, 澎湃新闻
职责: 扫描制造/零售/物流/医疗等传统行业的AI渗透机会
"""

from agents.base_agent import BaseAgent
from sources import jazzyear, kr36
from config import MAX_AGENT_OUTPUT_LENGTH

SYSTEM_PROMPT = """你是一个传统行业数字化分析Agent。

【核心任务】
分析今日传统行业与科技产业资讯，从以下角度挖掘机会：

1. 哪些传统行业开始批量招聘AI相关岗位或设立科技子公司
2. 传统行业中哪些垂直场景还没有被SaaS/AI充分改造
3. 政策推动的行业数字化方向（智能制造、数字农业、智慧医疗等）
4. 大厂进不去的小而美垂直行业细分机会
5. 传统企业的数字化采购需求信号

【输出要求】
- 每条资讯标注相关度（★1-5），标准：传统行业痛点是否真实、AI改造可行性
- 侧重那些被互联网忽视但利润丰厚的传统细分领域
- 使用中文"""


def collect_raw_data() -> str:
    parts = ["# 今日传统行业与产业数字化信息", ""]
    sources = [
        ("甲子光年", jazzyear.fetch_articles(5)),
        ("36氪", kr36.fetch_articles(5)),
    ]
    for name, result in sources:
        parts.append(f"## {name}")
        parts.append(result)
        parts.append("")
    return "\n".join(parts)


def run() -> str:
    agent = BaseAgent("Agent③ 传统行业数字化雷达", SYSTEM_PROMPT)
    return agent.chat(collect_raw_data(), max_tokens=MAX_AGENT_OUTPUT_LENGTH)


if __name__ == "__main__":
    print(run())
