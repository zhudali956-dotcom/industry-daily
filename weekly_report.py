"""周报生成器 - 每周日运行，汇总7天的机会信号"""

import json
import os
from datetime import date, timedelta
from agents.base_agent import BaseAgent
from agents.memory import load, get_trending_opportunities, get_daily_log
from config import WECHAT_WEBHOOK_URL


SYSTEM_PROMPT = """你是一个每周趋势分析编辑。

【输入】
过去7天每日简报的数据：包括每天的核心机会信号、资讯摘要。

【输出要求】
生成一份《本周趋势周报》，包含：

1. 本周趋势总览 - 本周最值得关注的3个方向
2. 热点追踪 - 哪些机会在本周持续出现，趋势在加强还是减弱
3. 新冒头信号 - 本周新出现的、值得关注的早期信号
4. 下周关注 - 建议下周重点跟踪的方向

使用 markdown 格式，简洁清晰。"""


def generate():
    """生成周报"""
    today = date.today()

    # 获取过去7天的数据
    trending = get_trending_opportunities(days=7)
    daily_log = get_daily_log(days=7)

    # 统计
    active_count = len([o for o in trending if o.get("status") == "active"])
    total_briefings = len(daily_log)

    # 组装输入
    parts = [
        f"# 本周数据概览",
        f"日期范围：{(today - timedelta(days=6)).isoformat()} ~ {today.isoformat()}",
        f"生成简报天数：{total_briefings}",
        f"活跃机会数：{active_count}",
        f"",
        f"## 每日日志",
    ]
    for log in reversed(daily_log):
        parts.append(f"- {log['date']}: {log.get('opportunity_count', 0)} 个机会")
        parts.append(f"  {log.get('summary', '')[:100]}")

    if trending:
        parts.append(f"\n## 本周追踪的机会")
        for o in trending[:10]:
            parts.append(f"- {o['title']} (出现{o.get('count',1)}次, 状态:{o['status']})")

    input_text = "\n".join(parts)

    agent = BaseAgent("周报生成器", SYSTEM_PROMPT)
    report = agent.chat(input_text, max_tokens=4000)

    return report


def push_weekly_report(report: str):
    """推送周报到企业微信"""
    if not WECHAT_WEBHOOK_URL:
        print("⚠ 未配置 Webhook URL，跳过推送")
        print(report)
        return

    from push.wechat_bot import push_briefing
    push_briefing(report, WECHAT_WEBHOOK_URL)
    print("✓ 周报已推送")


if __name__ == "__main__":
    print("生成周报...")
    report = generate()
    print(f"周报生成完毕 ({len(report)} 字符)")
    push_weekly_report(report)
