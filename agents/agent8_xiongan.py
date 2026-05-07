"""Agent⑧ 雄安新区综合雷达

信息源:
  - 雄安官网 https://www.xiongan.gov.cn/  → 政策公告/要闻（真实抓取）
  - 搜狗新闻 https://news.sogou.com/       → 全网雄安相关新闻（真实抓取）

职责: 从官方和媒体公开数据中提取雄安新区最新动态，不做任何编造

分析维度:
  ① 政策法规  — 雄安发布的新政策、条例、规划公示
  ② 企业产业  — 央企搬迁、企业入驻、产业园区、招商引资
  ③ 城市建设  — 基础设施进度、公共设施、交通
  ④ 民生社会  — 人口人才、公共服务、教育医疗、住房
  ⑤ 生态创新  — 白洋淀治理、数字雄安、智慧城市
"""

from agents.base_agent import BaseAgent
from sources import xiongan
from config import MAX_AGENT_OUTPUT_LENGTH

SYSTEM_PROMPT = """你是一个雄安新区动态分析Agent。

【核心原则】
- 严格基于采集到的真实信息进行分析，绝不编造任何数据
- 每一条分析都要有对应的信息源支撑
- 如果某个维度当天没有数据，明确标注"今日无相关数据"，不要自行补充

【分析维度】
从以下5个维度整理今日雄安动态（每个维度下用★标注相关度）：

1. 政策·规划 — 雄安发布的新政策、条例、指导意见、规划公示
   - 标注具体文件名或政策名称

2. 企业·产业 — 企业入驻/搬迁、央企落地、产业园区进展、招商引资
   - 列举具体企业名称和项目

3. 城建·交通 — 基础设施进度、道路、城际铁路、管廊、公共设施
   - 标注具体项目进度

4. 民生·社会 — 人口导入、人才政策、学校、医院、住房、公共服务
   - 标注具体数字和进展

5. 生态·创新 — 白洋淀治理、千年秀林、数字人民币、智慧城市
   - 标注具体项目和最新数据

【输出要求】
- 每条动态后标注来源 (雄安官网 / 搜狗新闻)
- 使用中文，简洁客观"""


def run() -> str:
    """运行 Agent⑧ 雄安新区雷达"""
    raw_data = xiongan.fetch_all()
    if not raw_data or "暂无" in raw_data and len(raw_data) < 50:
        return "[雄安新区雷达] 今日所有数据源均无法访问，无数据可分析"

    agent = BaseAgent("Agent⑧ 雄安新区雷达", SYSTEM_PROMPT)
    result = agent.chat(raw_data, max_tokens=MAX_AGENT_OUTPUT_LENGTH)
    return result


if __name__ == "__main__":
    print(run())
