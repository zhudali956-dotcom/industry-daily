"""行业前沿日报 - 纯静态新闻站生成器
运行: python render_news.py
输出: site/index.html （可直接双击打开或部署到任何静态托管）
"""

import os
import re
import html
import argparse
from datetime import date
from concurrent.futures import ThreadPoolExecutor, as_completed

import agents.agent1_ai_radar as agent1
import agents.agent2_market_demand as agent2
import agents.agent3_traditional_industry as agent3
import agents.agent4_indie_dev as agent4
import agents.agent5_policy_capital as agent5
import agents.agent6_money_radar as agent6
import agents.agent8_xiongan as agent8

SITE_DIR = os.path.join(os.path.dirname(__file__), "site")

INDUSTRIES = [
    {"id": "ai",       "name": "AI·科技",        "short": "AI",    "color": "#2563eb", "bg": "#eff6ff", "module": agent1},
    {"id": "market",   "name": "市场·需求",      "short": "市场",  "color": "#059669", "bg": "#ecfdf5", "module": agent2},
    {"id": "trad",     "name": "传统行业·数字化","short": "传统",  "color": "#d97706", "bg": "#fffbeb", "module": agent3},
    {"id": "indie",    "name": "出海·全球化",    "short": "出海",  "color": "#7c3aed", "bg": "#f5f3ff", "module": agent4},
    {"id": "policy",   "name": "政策·资本风向",  "short": "政策",  "color": "#dc2626", "bg": "#fef2f2", "module": agent5},
    {"id": "money",    "name": "赚钱机会雷达",   "short": "商机",  "color": "#0891b2", "bg": "#ecfeff", "module": agent6},
    {"id": "xiongan",  "name": "雄安新区",       "short": "雄安",  "color": "#e11d48", "bg": "#fff1f2", "module": agent8},
]


def run_agent(ind):
    """Run a single agent and return its output."""
    try:
        output = ind["module"].run()
        return ind, output
    except Exception as e:
        return ind, f"[{ind['name']} Error] {e}"


def run_all_agents(selected=None):
    """Run all (or selected) agents in parallel."""
    targets = [ind for ind in INDUSTRIES if selected is None or ind["id"] in selected]
    results = {}
    with ThreadPoolExecutor(max_workers=6) as pool:
        fut_map = {pool.submit(run_agent, ind): ind for ind in targets}
        for fut in as_completed(fut_map):
            ind, output = fut.result()
            results[ind["id"]] = {"info": ind, "content": output or "暂无内容"}
    return results


def md_to_html(text):
    """Simple markdown to HTML conversion for common patterns."""
    text = html.escape(text)
    # Headers
    text = re.sub(r'^### (.+)$', r'<h4>\1</h4>', text, flags=re.MULTILINE)
    text = re.sub(r'^## (.+)$', r'<h3>\1</h3>', text, flags=re.MULTILINE)
    text = re.sub(r'^# (.+)$', r'<h2>\1</h2>', text, flags=re.MULTILINE)
    # Bold & italic
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', text)
    # Inline code
    text = re.sub(r'`(.+?)`', r'<code>\1</code>', text)
    # Links
    text = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2" target="_blank">\1</a>', text)
    # Horizontal rules
    text = re.sub(r'^---+$', r'<hr>', text, flags=re.MULTILINE)
    # Bullet lists
    text = re.sub(r'^- (.+)$', r'<li>\1</li>', text, flags=re.MULTILINE)
    text = re.sub(r'(<li>.*</li>\n?)+', lambda m: f'<ul>{m.group(0)}</ul>', text, flags=re.DOTALL)
    # Numbered lists
    text = re.sub(r'^\d+\.\s+(.+)$', r'<li>\1</li>', text, flags=re.MULTILINE)
    text = re.sub(r'(?:<li>.*</li>\n?)+', lambda m: f'<ol>{m.group(0)}</ol>', text, flags=re.DOTALL)
    # Paragraphs (double newlines)
    paragraphs = re.split(r'\n\n+', text)
    result = []
    for p in paragraphs:
        p = p.strip()
        if not p or p.startswith('<h') or p.startswith('<ul') or p.startswith('<ol') or p.startswith('<hr'):
            result.append(p)
        else:
            result.append(f'<p>{p}</p>')
    return '\n'.join(result)


def extract_headline(text):
    """Extract the first meaningful headline from agent output."""
    for line in text.strip().split('\n'):
        line = line.strip()
        if line.startswith('#') or line.startswith('**') and len(line) > 10:
            return line.strip('#* ')
    # Fallback: first non-empty line
    for line in text.strip().split('\n'):
        line = line.strip()
        if line and len(line) > 5:
            return line[:80]
    return "行业动态"


def extract_excerpt(text, max_len=200):
    """Extract a short excerpt from the content."""
    plain = re.sub(r'[#*`\[\]]', '', text)
    plain = re.sub(r'\s+', ' ', plain).strip()
    if len(plain) <= max_len:
        return plain
    return plain[:max_len].rsplit(' ', 1)[0] + '...'


def generate_html(results, today):
    """Generate the complete static news site HTML."""
    articles = {}
    for ind_id, data in results.items():
        articles[ind_id] = {
            "headline": extract_headline(data["content"]),
            "excerpt": extract_excerpt(data["content"]),
            "html": md_to_html(data["content"]),
            "info": data["info"],
        }

    nav_items = "".join(
        f'<button class="nav-btn" data-tab="{ind_id}" style="--accent:{data["info"]["color"]}" onclick="switchTab(\'{ind_id}\')">{data["info"]["name"]}</button>'
        for ind_id, data in results.items()
    )

    cards_html = ""
    details_html = ""
    first = True
    for ind_id, data in results.items():
        art = articles[ind_id]
        info = data["info"]
        active = " active" if first else ""
        cards_html += f"""
        <div class="industry-section{active}" id="section-{ind_id}">
          <div class="section-header" style="border-left-color:{info['color']}">
            <h2>{info['name']}</h2>
            <span class="section-count">{len(art['html'])}字</span>
          </div>
          <div class="news-card" onclick="toggleDetail('detail-{ind_id}')">
            <div class="card-badge" style="background:{info['color']}">{info['short']}</div>
            <h3 class="card-title">{art['headline']}</h3>
            <p class="card-excerpt">{art['excerpt']}</p>
            <div class="card-meta">
              <span>{today}</span>
              <span class="read-more">阅读全文 →</span>
            </div>
          </div>
        </div>"""

        details_html += f"""
        <div class="detail-overlay" id="detail-{ind_id}" onclick="closeDetail(event, 'detail-{ind_id}')">
          <div class="detail-panel">
            <button class="detail-close" onclick="closeDetail(event, 'detail-{ind_id}')">&times;</button>
            <div class="detail-header" style="border-top-color:{info['color']}">
              <span class="detail-badge" style="background:{info['color']}">{info['name']}</span>
              <span class="detail-date">{today}</span>
            </div>
            <div class="detail-body">
              {art['html']}
            </div>
          </div>
        </div>"""
        first = False

    headline_articles = []
    for ind_id, data in results.items():
        art = articles[ind_id]
        info = data["info"]
        headline_articles.append({
            "id": ind_id,
            "title": art["headline"],
            "excerpt": art["excerpt"],
            "color": info["color"],
            "short": info["short"],
        })

    # Build hero section (first 3 as featured)
    hero_items = headline_articles[:3]
    hero_primary = hero_items[0] if hero_items else None
    hero_side = hero_items[1:3] if len(hero_items) > 1 else []

    hero_html = ""
    if hero_primary:
        hero_html = f"""
        <div class="hero">
          <div class="hero-main" onclick="switchTab('{hero_primary["id"]}')" style="cursor:pointer">
            <span class="hero-badge" style="background:{hero_primary['color']}">{hero_primary['short']}</span>
            <h2 class="hero-title">{hero_primary['title']}</h2>
            <p class="hero-excerpt">{hero_primary['excerpt'][:150]}</p>
          </div>
          <div class="hero-side">"""
        for art in hero_side:
            hero_html += f"""
            <div class="hero-item" onclick="switchTab('{art['id']}')" style="cursor:pointer;border-left-color:{art['color']}">
              <span class="hero-item-badge" style="color:{art['color']}">{art['short']}</span>
              <h3 class="hero-item-title">{art['title']}</h3>
            </div>"""
        hero_html += """
          </div>
        </div>"""

    total_agents = len(results)
    today_cn = f"{today[0:4]}年{int(today[5:7])}月{int(today[8:10])}日"

    html_content = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>行业前沿日报 — {today_cn}</title>
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html {{ font-size: 16px; scroll-behavior: smooth; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Noto Sans SC", "Microsoft YaHei", sans-serif;
    background: #f5f5f5; color: #1a1a1a; line-height: 1.7; min-height: 100vh;
  }}

  /* Header */
  .site-header {{
    background: #fff; border-bottom: 1px solid #e5e7eb;
    position: sticky; top: 0; z-index: 100;
  }}
  .header-inner {{
    max-width: 1200px; margin: 0 auto; padding: 0 24px;
    display: flex; align-items: center; height: 64px; gap: 24px;
  }}
  .site-logo {{
    font-size: 1.35rem; font-weight: 800; letter-spacing: -0.02em;
    background: linear-gradient(135deg, #1a1a1a, #4b5563);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    white-space: nowrap;
  }}
  .site-logo small {{ font-weight: 400; font-size: 0.7rem; opacity: 0.5; -webkit-text-fill-color: #666; }}
  .header-date {{ margin-left: auto; font-size: 0.85rem; color: #6b7280; white-space: nowrap; }}

  /* Navigation */
  .nav-bar {{
    max-width: 1200px; margin: 0 auto; padding: 0 24px;
    display: flex; gap: 4px; overflow-x: auto; scrollbar-width: none;
    border-top: 1px solid #f0f0f0;
  }}
  .nav-bar::-webkit-scrollbar {{ display: none; }}
  .nav-btn {{
    flex-shrink: 0; padding: 10px 18px; border: none; background: transparent;
    font-size: 0.85rem; font-weight: 500; cursor: pointer; color: #6b7280;
    border-bottom: 2px solid transparent; transition: all 0.2s;
  }}
  .nav-btn:hover {{ color: #1a1a1a; background: #f9fafb; }}
  .nav-btn.active {{ color: var(--accent); border-bottom-color: var(--accent); font-weight: 600; }}

  /* Main container */
  .container {{ max-width: 1200px; margin: 0 auto; padding: 24px; }}

  /* Hero section */
  .hero {{
    display: grid; grid-template-columns: 1fr 1fr; gap: 20px;
    margin-bottom: 32px;
  }}
  .hero-main {{
    background: #fff; border-radius: 12px; padding: 32px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06); transition: box-shadow 0.2s;
  }}
  .hero-main:hover {{ box-shadow: 0 4px 12px rgba(0,0,0,0.1); }}
  .hero-badge {{ display: inline-block; padding: 3px 10px; border-radius: 4px; color: #fff; font-size: 0.75rem; font-weight: 600; margin-bottom: 12px; }}
  .hero-title {{ font-size: 1.5rem; font-weight: 700; line-height: 1.3; margin-bottom: 12px; color: #111; }}
  .hero-excerpt {{ font-size: 0.9rem; color: #6b7280; line-height: 1.6; }}
  .hero-side {{ display: flex; flex-direction: column; gap: 12px; }}
  .hero-item {{
    background: #fff; border-radius: 10px; padding: 20px 24px;
    border-left: 4px solid; box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    flex: 1; transition: box-shadow 0.2s;
  }}
  .hero-item:hover {{ box-shadow: 0 4px 12px rgba(0,0,0,0.1); }}
  .hero-item-badge {{ font-size: 0.7rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; }}
  .hero-item-title {{ font-size: 0.95rem; font-weight: 600; margin-top: 6px; color: #1f2937; }}

  /* Industry sections */
  .industry-section {{ display: none; }}
  .industry-section.active {{ display: block; }}
  .section-header {{
    display: flex; align-items: baseline; gap: 12px; margin-bottom: 20px;
    padding-left: 16px; border-left: 4px solid;
  }}
  .section-header h2 {{ font-size: 1.25rem; font-weight: 700; color: #111; }}
  .section-count {{ font-size: 0.8rem; color: #9ca3af; }}

  /* News card */
  .news-card {{
    background: #fff; border-radius: 10px; padding: 28px 32px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06); cursor: pointer;
    transition: all 0.2s; position: relative; overflow: hidden;
  }}
  .news-card:hover {{ box-shadow: 0 4px 16px rgba(0,0,0,0.1); transform: translateY(-1px); }}
  .card-badge {{
    display: inline-block; padding: 2px 8px; border-radius: 3px;
    color: #fff; font-size: 0.7rem; font-weight: 600; margin-bottom: 10px;
  }}
  .card-title {{ font-size: 1.1rem; font-weight: 600; color: #111; line-height: 1.4; margin-bottom: 10px; }}
  .card-excerpt {{ font-size: 0.85rem; color: #6b7280; line-height: 1.6; margin-bottom: 14px; }}
  .card-meta {{
    display: flex; justify-content: space-between; align-items: center;
    font-size: 0.78rem; color: #9ca3af;
  }}
  .read-more {{ color: #3b82f6; font-weight: 500; transition: color 0.2s; }}
  .news-card:hover .read-more {{ color: #2563eb; }}

  /* Detail overlay */
  .detail-overlay {{
    position: fixed; inset: 0; background: rgba(0,0,0,0.5);
    z-index: 200; display: none; align-items: center; justify-content: center;
    padding: 32px; backdrop-filter: blur(2px);
  }}
  .detail-overlay.open {{ display: flex; }}
  .detail-panel {{
    background: #fff; border-radius: 16px; max-width: 720px; width: 100%;
    max-height: 85vh; overflow-y: auto; box-shadow: 0 20px 60px rgba(0,0,0,0.3);
    position: relative; animation: slideUp 0.3s ease;
  }}
  @keyframes slideUp {{ from {{ opacity: 0; transform: translateY(20px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  .detail-close {{
    position: absolute; top: 16px; right: 16px; width: 36px; height: 36px;
    border-radius: 50%; border: none; background: #f3f4f6; cursor: pointer;
    font-size: 1.3rem; color: #6b7280; display: flex; align-items: center;
    justify-content: center; transition: all 0.2s; z-index: 1;
  }}
  .detail-close:hover {{ background: #e5e7eb; color: #111; }}
  .detail-header {{
    padding: 28px 32px 20px; border-top: 4px solid; display: flex;
    align-items: center; gap: 12px;
  }}
  .detail-badge {{ display: inline-block; padding: 3px 10px; border-radius: 4px; color: #fff; font-size: 0.75rem; font-weight: 600; }}
  .detail-date {{ font-size: 0.8rem; color: #9ca3af; }}
  .detail-body {{
    padding: 0 32px 32px; font-size: 0.95rem; color: #374151; line-height: 1.8;
  }}
  .detail-body h2 {{ font-size: 1.2rem; font-weight: 700; color: #111; margin: 24px 0 12px; }}
  .detail-body h3 {{ font-size: 1.05rem; font-weight: 600; color: #1f2937; margin: 20px 0 10px; }}
  .detail-body h4 {{ font-size: 0.95rem; font-weight: 600; color: #374151; margin: 16px 0 8px; }}
  .detail-body p {{ margin-bottom: 14px; }}
  .detail-body strong {{ color: #111; }}
  .detail-body ul, .detail-body ol {{ margin: 10px 0 14px; padding-left: 24px; }}
  .detail-body li {{ margin-bottom: 6px; }}
  .detail-body code {{
    background: #f3f4f6; padding: 1px 6px; border-radius: 3px;
    font-size: 0.85rem; font-family: "SF Mono", "Cascadia Code", monospace;
  }}
  .detail-body a {{ color: #3b82f6; text-decoration: underline; text-underline-offset: 2px; }}
  .detail-body hr {{ border: none; border-top: 1px solid #e5e7eb; margin: 20px 0; }}

  /* Footer */
  .site-footer {{
    text-align: center; padding: 32px 24px; color: #9ca3af; font-size: 0.8rem;
    border-top: 1px solid #e5e7eb; margin-top: 40px; background: #fff;
  }}

  /* Status bar */
  .status-bar {{
    display: flex; gap: 12px; padding: 12px 0 4px; flex-wrap: wrap;
  }}
  .status-dot {{
    display: inline-flex; align-items: center; gap: 4px;
    font-size: 0.75rem; color: #6b7280;
  }}
  .status-dot::before {{
    content: ''; width: 6px; height: 6px; border-radius: 50%;
    background: #10b981; display: inline-block;
  }}

  /* Responsive */
  @media (max-width: 768px) {{
    .hero {{ grid-template-columns: 1fr; }}
    .header-inner {{ padding: 0 16px; gap: 12px; }}
    .site-logo {{ font-size: 1.1rem; }}
    .header-date {{ font-size: 0.75rem; }}
    .nav-bar {{ padding: 0 12px; }}
    .nav-btn {{ padding: 10px 12px; font-size: 0.8rem; }}
    .container {{ padding: 16px; }}
    .hero-main {{ padding: 24px; }}
    .hero-title {{ font-size: 1.25rem; }}
    .news-card {{ padding: 20px 24px; }}
    .detail-overlay {{ padding: 16px; }}
    .detail-panel {{ max-height: 90vh; }}
    .detail-header {{ padding: 24px 20px 16px; }}
    .detail-body {{ padding: 0 20px 24px; }}
  }}

  @media (prefers-color-scheme: dark) {{
    body {{ background: #111; color: #e5e7eb; }}
    .site-header {{ background: #1a1a1a; border-color: #2d2d2d; }}
    .site-logo {{ background: linear-gradient(135deg, #e5e7eb, #9ca3af); -webkit-background-clip: text; }}
    .nav-bar {{ border-color: #2d2d2d; }}
    .nav-btn {{ color: #9ca3af; }}
    .nav-btn:hover {{ color: #e5e7eb; background: #222; }}
    .hero-main, .hero-item, .news-card {{ background: #1a1a1a; box-shadow: 0 1px 3px rgba(0,0,0,0.3); }}
    .hero-title, .card-title, .section-header h2 {{ color: #f3f4f6; }}
    .hero-excerpt, .card-excerpt {{ color: #9ca3af; }}
    .hero-item-title {{ color: #d1d5db; }}
    .card-meta {{ color: #6b7280; }}
    .detail-panel {{ background: #1a1a1a; }}
    .detail-body {{ color: #d1d5db; }}
    .detail-body h2, .detail-body h3, .detail-body strong {{ color: #f3f4f6; }}
    .detail-body code {{ background: #2d2d2d; }}
    .detail-body hr {{ border-color: #2d2d2d; }}
    .detail-close {{ background: #2d2d2d; color: #9ca3af; }}
    .detail-close:hover {{ background: #374151; color: #e5e7eb; }}
    .site-footer {{ background: #1a1a1a; border-color: #2d2d2d; }}
    .status-dot {{ color: #9ca3af; }}
  }}
</style>
</head>
<body>

<header class="site-header">
  <div class="header-inner">
    <div class="site-logo">行业前沿日报 <small>· INDUSTRY DAILY</small></div>
    <div class="header-date">{today_cn} · {total_agents} 个行业</div>
  </div>
  <nav class="nav-bar">
    <button class="nav-btn active" data-tab="all" style="--accent:#111" onclick="switchTab('all')">全部</button>
    {nav_items}
  </nav>
</header>

<main class="container">
  <!-- Hero -->
  {hero_html}

  <!-- Status -->
  <div class="status-bar">
    <span class="status-dot">今日更新</span>
    <span style="font-size:0.75rem;color:#9ca3af">点击卡片阅读全文</span>
  </div>

  <!-- Content -->
  <div id="content-area">
    <div class="industry-section active" id="section-all">
      <div class="section-header" style="border-left-color:#6b7280">
        <h2>全部行业</h2>
        <span class="section-count">{total_agents} 个行业</span>
      </div>
    </div>
    {cards_html}
  </div>
</main>

<footer class="site-footer">
  行业前沿日报 · 基于多Agent智能采集 · {today_cn}
</footer>

<!-- Detail overlays -->
{details_html}

<script>
function switchTab(tabId) {{
  document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
  document.querySelectorAll('.industry-section').forEach(s => s.classList.remove('active'));
  const btn = document.querySelector(`.nav-btn[data-tab="${{tabId}}"]`);
  if (btn) btn.classList.add('active');
  if (tabId === 'all') {{
    document.querySelectorAll('.industry-section').forEach(s => s.classList.add('active'));
  }} else {{
    const sec = document.getElementById('section-' + tabId);
    if (sec) sec.classList.add('active');
  }}
  window.scrollTo({{ top: 0, behavior: 'smooth' }});
}}

function toggleDetail(id) {{
  const el = document.getElementById(id);
  if (el) el.classList.add('open');
}}

function closeDetail(e, id) {{
  if (e.target.classList.contains('detail-overlay')) {{
    document.getElementById(id).classList.remove('open');
  }}
}}

document.addEventListener('keydown', function(e) {{
  if (e.key === 'Escape') {{
    document.querySelectorAll('.detail-overlay.open').forEach(el => el.classList.remove('open'));
  }}
}});
</script>
</body>
</html>"""

    return html_content


def main():
    parser = argparse.ArgumentParser(description="行业前沿日报 - 静态新闻站生成器")
    parser.add_argument("--agents", type=str, default=None,
                        help="指定Agent（逗号分隔）: ai,market,trad,indie,policy,money")
    parser.add_argument("--output", type=str, default=None,
                        help="输出目录（默认: site/）")
    args = parser.parse_args()

    today = date.today().isoformat()
    selected = args.agents.split(",") if args.agents else None

    out_dir = args.output or SITE_DIR
    os.makedirs(out_dir, exist_ok=True)

    # Validate agent IDs
    valid_ids = {ind["id"] for ind in INDUSTRIES}
    if selected:
        invalid = [a for a in selected if a not in valid_ids]
        if invalid:
            print(f"无效的Agent ID: {invalid}")
            print(f"可用: {', '.join(sorted(valid_ids))}")
            return

    print(f"行业前沿日报生成器 — {today}")
    print(f"运行Agent: {'全部' if not selected else ', '.join(selected)}")
    print("-" * 40)

    results = run_all_agents(selected)

    print(f"成功: {len(results)}/{len(INDUSTRIES) if not selected else len(selected)}")
    for ind_id, data in results.items():
        content_len = len(data["content"])
        print(f"  [OK] {data['info']['name']} ({content_len} 字)")

    if not results:
        print("所有Agent均失败，退出")
        return

    html_content = generate_html(results, today)

    out_path = os.path.join(out_dir, "index.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"\n✓ 站点已生成: {out_path}")
    print(f"  （可直接双击打开，或部署到任意静态托管服务）")


if __name__ == "__main__":
    main()
