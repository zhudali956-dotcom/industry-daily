"""一键部署脚本 — 生成新闻站并推送到 GitHub Pages
用法: python deploy_news.py [--agents ai,market,...]
首次使用需先执行:
    git remote add origin https://github.com/Zhudali956-dotcom/industry-daily.git
"""

import os
import sys
import subprocess
import argparse
from datetime import date


def run(cmd, desc):
    print(f"→ {desc}...")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  ✗ 失败: {result.stderr.strip()}")
        sys.exit(1)
    if result.stdout.strip():
        print(f"  {result.stdout.strip()}")
    return result.stdout.strip()


def main():
    parser = argparse.ArgumentParser(description="一键部署行业新闻站到 GitHub Pages")
    parser.add_argument("--agents", type=str, default=None)
    args = parser.parse_args()

    today = date.today().isoformat()
    print(f"=" * 50)
    print(f"  行业前沿日报 — 一键部署 {today}")
    print(f"=" * 50)

    # Step 1: 生成站点
    cmd = f"python render_news.py"
    if args.agents:
        cmd += f" --agents {args.agents}"
    run(cmd, "生成静态站点")

    # Step 2: 确保所有文件已提交
    run("git add -A", "暂存文件")
    status = subprocess.run("git status --porcelain", shell=True, capture_output=True, text=True).stdout.strip()
    if status:
        run(f'git commit -m "每日更新 - {today}"', "提交更改")
    else:
        print("  （无新更改，跳过提交）")

    # Step 3: 推送主分支
    run("git push origin main", "推送代码到 GitHub")

    # Step 4: 部署 site/ 到 gh-pages 分支
    run("npx gh-pages --dist site --dotfiles", "部署站点到 GitHub Pages")

    print(f"\n✓ 部署完成！")
    print(f"  访问地址: https://zhudali956-dotcom.github.io/industry-daily/")
    print(f"  （首次部署需等待 1-2 分钟生效）")


if __name__ == "__main__":
    main()
