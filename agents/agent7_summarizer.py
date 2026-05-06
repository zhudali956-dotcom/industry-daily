"""Agent⑥ 机会汇总与交叉验证
- 接收所有Agent的输出
- 生成最终《每日机会简报》
- 更新记忆层（跨日追踪）
"""

from agents.base_agent import BaseAgent
from agents.memory import track_opportunities, get_status_summary


SYSTEM_PROMPT = """你是一个机会汇总简报编辑。

【核心任务】
将多个Agent的扫描结果交叉验证，整理为一份简洁的《每日机会简报》。

要求：
1. 提炼1-3个最有价值的创业机会信号（跨Agent交叉验证的优先）
2. 每个机会分析务必包含：机会描述、市场信号、可执行性判断
3. 如果信息不足以提炼机会，如实说明，不要硬凑

【输出格式】
使用以下结构输出（纯文本，markdown格式）：

# 📋 每日机会简报 — {当前日期}

## 🔥 今日机会信号

### 机会1：{标题}
**机会描述：** ...
**市场信号：** ...
**适合谁做：** [单人/团队] | [技术门槛：低/中/高]
**最小成本验证：** ...
**风险提示：** ...

### 机会2：...

## 📰 今日重要资讯
- {标题}（相关度：★★★）
...

请确保内容专业、简洁，适合在微信群中阅读。"""


def run(agent_outputs: dict[str, str]) -> str:
    """运行 Agent⑥，生成每日简报并更新记忆层"""
    combined = []
    for name, output in agent_outputs.items():
        if output:
            combined.append(f"## {name}\n{output}")

    # 获取记忆层上下文（昨日追踪状态）
    memory_context = get_status_summary()

    today_str = __import__("datetime").date.today().isoformat()
    agent = BaseAgent("Agent⑥ 汇总编辑", SYSTEM_PROMPT)
    user_message = (
        f"以下为今日多个Agent的扫描结果，请交叉验证后整理为一份《每日机会简报》。\n"
        f"当前日期：{today_str}\n\n"
        f"{chr(10).join(combined)}\n\n"
        f"【记忆层参考】\n{memory_context}"
    )
    result = agent.chat(user_message, max_tokens=3000)

    # 更新记忆层
    track_opportunities(result, list(agent_outputs.keys()))

    return result


if __name__ == "__main__":
    test = {"Agent① 测试": "今日HN上出现3个AI项目..."}
    print(run(test))
