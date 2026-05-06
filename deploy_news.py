"""一键部署脚本 — 生成新闻站并推送到 GitHub Pages
用法: python deploy_news.py [--agents ai,market,...]

认证方式（按优先级）:
  1. 环境变量 GITHUB_TOKEN
  2. deploy_token.txt 文件（已 gitignore）
"""

import os
import sys
import subprocess
import argparse
from datetime import date

BASE_DIR = os.path.dirname(__file__)
SITE_DIR = os.path.join(BASE_DIR, "site")
GITHUB_USER = "zhudali956-dotcom"
GITHUB_REPO = "industry-daily"


def get_token():
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        return token
    token_file = os.path.join(BASE_DIR, "deploy_token.txt")
    if os.path.exists(token_file):
        with open(token_file) as f:
            return f.read().strip()
    print("✗ 未找到 GitHub Token！")
    print("  方式1: set GITHUB_TOKEN=你的token")
    print("  方式2: 在 deploy_token.txt 中写入 token")
    sys.exit(1)


def repo_url(token):
    return f"https://{GITHUB_USER}:{token}@github.com/{GITHUB_USER}/{GITHUB_REPO}.git"


def run(cmd, desc, cwd=None, fatal=True, capture=True):
    if desc:
        print(f"→ {desc}...")
    result = subprocess.run(cmd, shell=True, capture_output=capture, text=True, cwd=cwd or BASE_DIR)
    if result.returncode != 0:
        if fatal:
            print(f"  ✗ 失败: {(result.stderr or result.stdout or '').strip()[:200]}")
            sys.exit(1)
    if capture and result.stdout.strip():
        for line in result.stdout.strip().split("\n")[:2]:
            print(f"  {line}")
    if not capture:
        print(result.stdout or "" + result.stderr or "")
    return result


def main():
    parser = argparse.ArgumentParser(description="一键部署行业新闻站到 GitHub Pages")
    parser.add_argument("--agents", type=str, default=None)
    args = parser.parse_args()

    today = date.today().isoformat()
    token = get_token()
    url = repo_url(token)

    print("=" * 50)
    print(f"  行业前沿日报 — 一键部署 {today}")
    print("=" * 50)

    # Step 1: 生成站点
    cmd = "python render_news.py"
    if args.agents:
        cmd += f" --agents {args.agents}"
    run(cmd, "生成静态站点")

    # Step 2: 部署 site/ 到 gh-pages
    print("\n[部署] 推送到 GitHub Pages...")
    run("git init", None, cwd=SITE_DIR)
    run('git config user.email "deploy@bot.local"', None, cwd=SITE_DIR, capture=False)
    run('git config user.name "Deploy Bot"', None, cwd=SITE_DIR, capture=False)
    run("git checkout -b gh-pages", None, cwd=SITE_DIR, capture=False)
    run("git add -A", "暂存站点文件", cwd=SITE_DIR)
    run(f'git commit -m "deploy {today}"', "", cwd=SITE_DIR, fatal=False)
    run(f"git push {url} gh-pages --force", "推送到 gh-pages", cwd=SITE_DIR)
    # Cleanup temp .git in site/
    run("rm -rf .git", None, cwd=SITE_DIR, fatal=False, capture=False)

    # Step 3: 提交并推送主分支代码
    print("\n[代码] 推送主分支...")
    run("git add -A", "暂存代码变更")
    status = subprocess.run("git status --porcelain", shell=True, capture_output=True, text=True,
                           cwd=BASE_DIR).stdout.strip()
    if status:
        run(f'git commit -m "每日更新 - {today}"', "提交代码变更")
        run(f"git push {url} main", "推送代码到 main")
    else:
        print("  （无代码变更，跳过）")

    print(f"\n✓ 部署完成！")
    print(f"  访问地址: https://{GITHUB_USER}.github.io/{GITHUB_REPO}/")


if __name__ == "__main__":
    main()
