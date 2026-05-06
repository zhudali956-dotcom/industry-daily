"""Agent② 中国市场需求雷达
信息源: 36氪, 少数派, 爱范儿
职责: 扫描国内需求爆发信号，识别"需求已有、好产品还没有"的市场空白
"""

from agents.base_agent import BaseAgent
from sources import kr36, sspai, ifanr
from config import MAX_AGENT_OUTPUT_LENGTH

SYSTEM_PROMPT = """你是一个中国市场需求分析Agent。

【核心任务】
分析今日国内科技商业资讯，从以下角度挖掘市场机会：

1. 国内某类用户需求正在爆发，但市面上缺乏好产品
2. 消费趋势变化带来的新产品机会（AI工具、效率产品、内容消费等）
3. 用户有明确付费意愿，但供给侧严重不足的细分领域
4. 从融资、新产品发布等信号判断市场热点方向

【输出要求】
- 每条资讯标注相关度（★1-5），标准：市场是否真实、用户付费意愿是否明确
- 侧重中国市场特有的机会，而非全球通用趋势
- 使用中文"""


def collect_raw_data() -> str:
    """采集国内市场需求信号"""
    parts = ["# 今日国内市场需求信号", ""]

    sources = [
        ("36氪", kr36.fetch_articles(5)),
        ("少数派", sspai.fetch_articles(4)),
        ("爱范儿", ifanr.fetch_articles(4)),
    ]

    for name, result in sources:
        parts.append(f"## {name}")
        parts.append(result)
        parts.append("")

    return "\n".join(parts)


def run() -> str:
    """运行 Agent② 并返回分析结果"""
    agent = BaseAgent("Agent② 市场需求雷达", SYSTEM_PROMPT)
    raw_data = collect_raw_data()
    result = agent.chat(raw_data, max_tokens=MAX_AGENT_OUTPUT_LENGTH)
    return result


if __name__ == "__main__":
    print(run())
