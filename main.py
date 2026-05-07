"""主入口 - 多Agent并行版

运行方式:
  python main.py                  # 默认模式(①+②+④+⑥)
  python main.py --mode full      # 全部7个Agent
  python main.py --mode quick     # 仅Agent①(省钱)
  python main.py --mode 1,2,4,6   # 自定义组合
  python main.py --no-push
  python main.py --dry-run
"""

import os
import sys
import argparse
import traceback
from datetime import date
from concurrent.futures import ThreadPoolExecutor, as_completed

from config import DRY_RUN, WECHAT_WEBHOOK_URL


# ===== Agent注册表 =====
AGENT_REGISTRY = {
    "1": ("Agent① AI科技雷达",         "agents.agent1_ai_radar"),
    "2": ("Agent② 市场需求雷达",       "agents.agent2_market_demand"),
    "3": ("Agent③ 传统行业数字化",     "agents.agent3_traditional_industry"),
    "4": ("Agent④ 独立开发者出海",     "agents.agent4_indie_dev"),
    "5": ("Agent⑤ 政策资本风向",       "agents.agent5_policy_capital"),
    "6": ("Agent⑥ 赚钱机会雷达",       "agents.agent6_money_radar"),
    "7": ("Agent⑦ 汇总交叉验证",       "agents.agent7_summarizer"),
    "8": ("Agent⑧ 雄安新区雷达",       "agents.agent8_xiongan"),
}

# 预设模式
PRESET_MODES = {
    "quick":   ["1"],                    # 仅AI科技
    "default": ["1", "2", "4", "6"],     # 科技+市场+出海+赚钱
    "full":    ["1", "2", "3", "4", "5", "6", "7", "8"],  # 全部
}


def resolve_agents(mode: str) -> list[str]:
    if mode in PRESET_MODES:
        return PRESET_MODES[mode]
    keys = [k.strip() for k in mode.split(",")]
    return [k for k in keys if k in AGENT_REGISTRY]


def run_agent(key: str) -> tuple[str, str | None]:
    name, module_path = AGENT_REGISTRY[key]
    try:
        mod = __import__(module_path, fromlist=["run"])
        output = mod.run()
        return name, output
    except Exception as e:
        err = f"[{name} Error] {traceback.format_exc()}"
        return name, None


def parse_args():
    p = argparse.ArgumentParser(description="多Agent每日简报")
    p.add_argument("--mode", type=str, default="default")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--webhook", type=str, default=None)
    p.add_argument("--no-push", action="store_true")
    return p.parse_args()


def main():
    args = parse_args()
    today = date.today().isoformat()

    if args.dry_run or DRY_RUN:
        os.environ["DRY_RUN"] = "1"

    agent_keys = resolve_agents(args.mode)
    if not agent_keys:
        print("⚠ 无效模式, 可用: quick / default / full / 或逗号分隔(如 1,2,4,6)")
        sys.exit(1)

    agent_names = [AGENT_REGISTRY[k][0] for k in agent_keys]
    # 扫描Agent（不含汇总Agent⑦）
    scan_keys = [k for k in agent_keys if k != "7"]
    has_summarizer = "7" in agent_keys

    print("=" * 50)
    print(f"  每日简报生成 - {today}")
    print(f"  模式: {args.mode} | {', '.join(agent_names)}")
    if os.environ.get("DRY_RUN"):
        print("  【DRY RUN】")
    print("=" * 50)

    # === 步骤1: 并行运行扫描Agent ===
    print(f"\n[1/3] 运行 {len(scan_keys)} 个Agent（并行）...")
    agent_outputs = {}
    agent_errors = []
    done = 0

    with ThreadPoolExecutor(max_workers=6) as executor:
        fut_map = {executor.submit(run_agent, k): k for k in scan_keys}
        for fut in as_completed(fut_map):
            name, output = fut.result()
            done += 1
            status = "✓" if output else "✗"
            print(f"  [{done}/{len(scan_keys)}] {status} {name}")
            if output:
                agent_outputs[name] = output
            else:
                agent_errors.append(name)

    if not agent_outputs:
        print("  ⚠ 所有Agent均失败, 退出")
        sys.exit(1)

    if os.environ.get("DRY_RUN"):
        print("\n[Dry Run] 跳过汇总和推送")
        for name, out in agent_outputs.items():
            print(f"\n--- {name} ({len(out)} chars) ---")
            print(out[:200] + "..." if len(out) > 200 else out)
        return

    # === 步骤2: 汇总 ===
    briefing = ""
    if has_summarizer:
        print(f"\n[2/3] Agent⑦ 汇总生成简报...", end=" ", flush=True)
        try:
            from agents.agent7_summarizer import run as agent7_run
            briefing = agent7_run(agent_outputs)
            print(f"✓ ({len(briefing)} 字符)")
        except Exception as e:
            briefing = f"# 📋 每日简报 — {today}\n\n⚠️ 汇总失败, 使用原始输出\n\n"
            for name, out in agent_outputs.items():
                briefing += f"## {name}\n{out}\n\n"
            print(f"✗ {e}")
    else:
        # 没有汇总Agent时直接拼接
        briefing_parts = [f"# 📋 每日简报 — {today}\n"]
        for name, out in agent_outputs.items():
            briefing_parts.append(f"## {name}\n{out}")
        briefing = "\n\n".join(briefing_parts)

    if agent_errors:
        briefing += f"\n---\n⚠️ **运行状态**: {', '.join(agent_errors)} 失败, 其余正常。"

    # === 步骤3: 推送 ===
    if args.no_push:
        print("\n[3/3] ⏭ 跳过推送")
        print(f"\n📋 简报:\n{briefing}")
        return

    webhook_url = args.webhook or WECHAT_WEBHOOK_URL
    if webhook_url:
        print(f"\n[3/3] 推送到企业微信...", end=" ", flush=True)
        try:
            from push.wechat_bot import push_briefing
            result = push_briefing(briefing, webhook_url)
            if result.get("errcode") == 0:
                print("✓")
            else:
                print(f"⚠ {result}")
        except Exception as e:
            print(f"✗ {e}")
            print(f"\n📋 可手动复制:\n{briefing}")
    else:
        print("\n[3/3] ⚠ 未配置Webhook")
        print(f"\n📋 简报:\n{briefing}")

    print()
    print("=" * 50)
    print(f"  完成 | Agent: {done}/{len(scan_keys)} 成功")
    if agent_errors:
        print(f"  失败: {', '.join(agent_errors)}")
    print("=" * 50)


if __name__ == "__main__":
    main()
