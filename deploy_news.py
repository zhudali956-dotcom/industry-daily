"""一键部署脚本 — 生成新闻站并推送到 Netlify
用法: python deploy_news.py [--agents ai,market,...]

认证方式（按优先级）:
  1. 环境变量 NETLIFY_AUTH_TOKEN
  2. netlify_token.txt 文件（已 gitignore）
"""

import os
import sys
import subprocess
import argparse
from datetime import date

BASE_DIR = os.path.dirname(__file__)
SITE_DIR = os.path.join(BASE_DIR, "site")
NETLIFY_SITE_ID = "f6f680f3-ed4e-4add-91d0-d837c1a27fdd"
NETLIFY_SITE_URL = "https://industry-daily.netlify.app"


def get_token():
    token = os.environ.get("NETLIFY_AUTH_TOKEN")
    if token:
        return token
    token_file = os.path.join(BASE_DIR, "netlify_token.txt")
    if os.path.exists(token_file):
        with open(token_file) as f:
            return f.read().strip()
    print("✗ 未找到 Netlify Token！")
    print("  方式1: set NETLIFY_AUTH_TOKEN=你的token")
    print("  方式2: 在 netlify_token.txt 中写入 token")
    sys.exit(1)


def run(cmd, desc, cwd=None, fatal=True):
    if desc:
        print(f"→ {desc}...")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd or BASE_DIR)
    if result.returncode != 0:
        if fatal:
            print(f"  ✗ 失败: {(result.stderr or result.stdout or '').strip()[:300]}")
            sys.exit(1)
    if result.stdout.strip():
        for line in result.stdout.strip().split("\n")[:3]:
            print(f"  {line}")
    return result


def main():
    parser = argparse.ArgumentParser(description="一键部署行业新闻站到 Netlify")
    parser.add_argument("--agents", type=str, default=None)
    args = parser.parse_args()

    today = date.today().isoformat()
    token = get_token()

    print("=" * 50)
    print(f"  行业前沿日报 — 一键部署 {today}")
    print("=" * 50)

    # Step 1: 生成站点
    cmd = "python render_news.py"
    if args.agents:
        cmd += f" --agents {args.agents}"
    run(cmd, "生成静态站点")

    # Step 2: 部署到 Netlify
    print(f"\n[部署] 推送到 Netlify...")
    env = os.environ.copy()
    env["NETLIFY_AUTH_TOKEN"] = token
    deploy_cmd = (
        f"npx netlify-cli deploy --prod --dir . --site {NETLIFY_SITE_ID}"
    )
    run(deploy_cmd, "部署站点到 Netlify", cwd=SITE_DIR)

    # Step 3: 提交并推送代码到 GitHub（可选）
    print("\n[代码] 推送主分支...")
    run("git add -A", "暂存代码变更")
    status = subprocess.run("git status --porcelain", shell=True,
                           capture_output=True, text=True, cwd=BASE_DIR).stdout.strip()
    if status:
        run(f'git commit -m "每日更新 - {today}"', "提交代码变更")
        token_file = os.path.join(BASE_DIR, "deploy_token.txt")
        gh_token = ""
        if os.path.exists(token_file):
            with open(token_file) as f:
                gh_token = f.read().strip()
        if gh_token:
            gh_url = f"https://zhudali956-dotcom:{gh_token}@github.com/zhudali956-dotcom/industry-daily.git"
            run(f"git push {gh_url} main", "推送代码到 GitHub")
        else:
            print("  ⏭ 未配置 GitHub Token，跳过代码推送")
    else:
        print("  （无代码变更，跳过）")

    print(f"\n✓ 部署完成！")
    print(f"  访问地址: {NETLIFY_SITE_URL}")


if __name__ == "__main__":
    main()
