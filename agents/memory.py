"""记忆层 - 跨日机会追踪、趋势识别、自动归档

数据结构:
  opportunities: { opp_id: { title, first_seen, last_seen, count, status, log[] } }
  daily: { "2026-05-06": { agents_run, agent_errors, briefing_summary } }
"""

import json
import os
import re
from datetime import date, timedelta
from config import MEMORY_FILE


# ========== 机会追踪 ==========

def load():
    """加载记忆层"""
    if not os.path.exists(MEMORY_FILE):
        return {"opportunities": {}, "daily": {}}
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return {"opportunities": {}, "daily": {}}


def save(memory: dict):
    """保存记忆层"""
    os.makedirs(os.path.dirname(MEMORY_FILE), exist_ok=True)
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memory, f, ensure_ascii=False, indent=2)


def extract_opportunity_titles(briefing: str) -> list[str]:
    """从简报文本中提取机会标题"""
    titles = []
    for line in briefing.split("\n"):
        line = line.strip()
        # 匹配 "机会N：xxx" 或 "### 机会N：xxx"
        m = re.match(r"^#{0,3}\s*机会\d+[：:]\s*(.+)", line)
        if m:
            titles.append(m.group(1).strip())
    return titles


def track_opportunities(briefing: str, agents_run: list[str]):
    """从简报中提取机会并更新追踪记录"""
    memory = load()
    today = date.today().isoformat()
    opps = memory.get("opportunities", {})
    titles = extract_opportunity_titles(briefing)

    # 记录今日简报摘要
    if "daily" not in memory:
        memory["daily"] = {}
    memory["daily"][today] = {
        "agents_run": agents_run,
        "opportunity_count": len(titles),
        "summary": briefing[:300]
    }

    for title in titles:
        # 查找是否已存在相似机会
        found = None
        for oid, opp in opps.items():
            if opp.get("title", "") == title:
                found = oid
                break
            # 模糊匹配：标题相似度
            if len(set(opp.get("title", "")) & set(title)) / max(len(title), 1) > 0.6:
                found = oid
                break

        if found:
            opps[found]["last_seen"] = today
            opps[found]["count"] = opps[found].get("count", 1) + 1
            opps[found]["agents"] = list(set(opps[found].get("agents", []) + agents_run))
            opps[found]["status"] = "active"
            opps[found]["log"].append({"date": today, "agents": agents_run})
        else:
            oid = f"opp_{len(opps) + 1:03d}"
            opps[oid] = {
                "title": title,
                "first_seen": today,
                "last_seen": today,
                "count": 1,
                "status": "active",
                "agents": agents_run,
                "log": [{"date": today, "agents": agents_run}],
            }

    # 自动归档：超过7天未出现的机会标记为 stale
    for oid, opp in opps.items():
        if opp["status"] == "active":
            last = opp.get("last_seen", "")
            if last and (date.today() - date.fromisoformat(last)).days >= 7:
                opp["status"] = "stale"

    memory["opportunities"] = opps
    save(memory)


def get_trending_opportunities(days: int = 7) -> list[dict]:
    """获取近期活跃机会（用于周报或上下文）"""
    memory = load()
    opps = memory.get("opportunities", {})
    cutoff = date.today() - timedelta(days=days)
    trending = []
    for opp in opps.values():
        if opp.get("status") == "active" or (
            opp.get("last_seen") and
            date.fromisoformat(opp["last_seen"]) >= cutoff
        ):
            trending.append(opp)
    # 按出现次数排序
    trending.sort(key=lambda x: x.get("count", 0), reverse=True)
    return trending


def get_daily_log(days: int = 7) -> list[dict]:
    """获取最近几天的运行日志"""
    memory = load()
    daily = memory.get("daily", {})
    logs = []
    for i in range(days):
        d = (date.today() - timedelta(days=i)).isoformat()
        if d in daily:
            logs.append({"date": d, **daily[d]})
    return logs


def get_status_summary() -> str:
    """生成记忆层状态摘要（简短的文本）"""
    opps = load().get("opportunities", {})
    active = [o for o in opps.values() if o.get("status") == "active"]
    stale = [o for o in opps.values() if o.get("status") == "stale"]
    lines = [
        f"📊 机会追踪状态",
        f"追踪中: {len(active)} 个 | 已归档: {len(stale)} 个",
    ]
    if active:
        lines.append("活跃机会:")
        for o in active[:5]:
            lines.append(f"  - {o['title']} (出现{o.get('count',1)}次)")
    return "\n".join(lines)


if __name__ == "__main__":
    # 测试
    test_briefing = """
## 🔥 今日机会信号
### 机会1：AI利润追踪工具
### 机会2：AI虚拟宠物App
"""
    track_opportunities(test_briefing, ["Agent①"])
    print(get_status_summary())
