#!/usr/bin/env python3
"""githubtools.py — 每日 GitHub AI 小工具(⑭)

用法:
    .venv/bin/python 系统/tools/githubtools.py            # 生成今日日报
    .venv/bin/python 系统/tools/githubtools.py --date 2026-12-25
    .venv/bin/python 系统/tools/githubtools.py --dry-run
    .venv/bin/python 系统/tools/githubtools.py --limit 10 --days 7

逻辑:
  1. GitHub Search API: created:>(today-days) 的 AI/LLM/agent 仓库(按 stars 排)
  2. 过滤: 先剔除 junk(破甲/NSFW/awesome/教程…) 与 fork/archived、无 license,
     剩下的按 stargazers_count 取前 10 →「这几天收藏多」的代理指标
  3. 今日重点 = Top1;抓它的 README → 追加到日报的「今日重点 README」段
  4. 写 系统/日报/YYYY-MM-DD-AI小工具.md

限流: 匿名 Search API 10 次/分钟; 403 时会等 X-RateLimit-Reset 重试。
"""
import argparse
import json
import re
import time
from datetime import date, timedelta
from pathlib import Path

import requests

VAULT = next(p for p in Path(__file__).resolve().parents if (p / "20知识库").is_dir())
OUT = VAULT / "系统" / "日报"
UA = "mynote-githubtools"
H = {"Accept": "application/vnd.github+json", "User-Agent": UA}

BAD = re.compile(
    r"(jailbreak|破甲|uncensored|nsfw|porn|adult|awesome|interview|面经|教程|教程|"
    r"course|tutorial|cheat|leak|破解|盗版|aff|引流)", re.I)


def search(query, per_page=100):
    """GitHub Search API 带重试/限流等待。"""
    url = "https://api.github.com/search/repositories"
    for attempt in range(4):
        try:
            r = requests.get(url, params={"q": query, "sort": "stars", "order": "desc",
                                          "per_page": per_page}, headers=H, timeout=30)
        except Exception as e:  # noqa: BLE001
            print(f"  网络错误: {type(e).__name__}: {str(e)[:80]}")
            time.sleep(3)
            continue
        if r.status_code == 200:
            return r.json()
        print(f"  HTTP {r.status_code}: {r.text[:120].replace(chr(10), ' ')}")
        if r.status_code in (403, 429):
            reset = r.headers.get("X-RateLimit-Reset")
            wait = int(reset) - int(time.time()) + 2 if reset else 60
            if wait <= 120:
                print(f"  search 限流,等 {wait}s 再试…")
                time.sleep(max(wait, 1))
                continue
        time.sleep(5)
    return None


def fetch_readme(it):
    """用 raw.githubusercontent 拉 README(不占 API core 额度)。"""
    full = it["full_name"]
    br = it.get("default_branch") or "main"
    for name in ("README.md", " readme.md".strip(), "README.zh-CN.md", "README_EN.md", "README.rst"):
        url = f"https://raw.githubusercontent.com/{full}/{br}/{name}"
        try:
            r = requests.get(url, timeout=25)
            if r.status_code == 200 and r.text.strip():
                return r.text, url
        except Exception:  # noqa: BLE001
            pass
    return "", ""


def find_candidates(days, limit):
    since = (date.today() - timedelta(days=days)).isoformat()
    allitems = {}
    for kw in ("AI", "LLM", "agent"):
        q = f"created:>{since} {kw} stars:>20"
        print(f"→ search: {q}")
        d = search(q)
        if not d:
            continue
        print(f"   total {d.get('total_count')} · got {len(d.get('items', []))}")
        for it in d.get("items", []):
            allitems[it["full_name"]] = it
        time.sleep(2)

    cands = []
    for it in allitems.values():
        txt = (it.get("full_name", "") + " " + (it.get("description") or "")).lower()
        if BAD.search(txt):
            continue
        if it.get("fork") or it.get("archived"):
            continue
        if not it.get("license"):
            continue
        if it.get("stargazers_count", 0) < 20:
            continue
        cands.append(it)
    cands.sort(key=lambda x: (x.get("stargazers_count", 0), x.get("created_at", "")), reverse=True)
    return cands[:limit], len(allitems), since


def render(it, idx, top, readme, readme_url):
    stars = it.get("stargazers_count", 0)
    return f"""| {idx} | [{it['full_name']}]({it['html_url']}) | {stars} | {(it.get('description') or '').strip().replace('|', '¦')[:120]} | {it.get('language') or '—'} | {it.get('created_at', '')[:10]} |
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=date.today().isoformat())
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    dd = date.fromisoformat(a.date)

    cands, n_all, since = find_candidates(a.days, a.limit)
    print(f"→ 候选 {n_all} 个 → 过滤后取 {len(cands)} 个")

    lines = [f"# 每日 GitHub AI 小工具 · {a.date}", "",
             f"> 扫描: GitHub Search API,`created:>{since}`(近 {a.days} 天新建) · AI / LLM / agent · stars>20",
             "> 过滤: 去破甲/NSFW/awesome/教程等; 非 fork/archived; 有 license",
             "> 排序: **stargazers 数**(新建仓库的星基本都来自这几天)→ 前 10",
             "> 生成:`系统/tools/githubtools.py`", "",
             "## 今日 10 个开源 AI 小工具", "",
             "| # | 工具 | ★ | 一句话 | 语言 | 创建 |",
             "|---:|---|---:|---|---|---|"]
    for i, it in enumerate(cands, 1):
        lines.append(render(it, i, cands, None, None).rstrip("\n"))

    if cands:
        top = cands[0]
        readme, rurl = fetch_readme(top)
        lines += ["", f"## 今日重点：{top['full_name']}", "",
                  f"- 仓库: {top['html_url']}",
                  f"- 一句话: {(top.get('description') or '').strip()}",
                  f"- ★ {top.get('stargazers_count', 0)} · fork {top.get('forks_count', 0)} · {top.get('language') or '?'} · created {top.get('created_at', '')[:10]} · {(top.get('license') or {}).get('spdx_id', '?')}",
                  f"- 主页: {top.get('homepage') or '—'}",
                  "", "### 具体介绍", "",
                  "（待今日 agent 读下方 README 补写：它是什么 / 亮点 / 限制）",
                  "", "### README", ""]
        lines += ["```markdown", readme[:6000].replace("```", "'''"), "```"]
        lines += ["", f"README 原文: {rurl or '—'}"]
    else:
        lines += ["", "**今日没有找到符合条件的仓库。**"]

    text = "\n".join(lines) + "\n"
    if a.dry_run:
        print(text[:4000])
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{a.date}-AI小工具.md"
    out.write_text(text, encoding="utf-8")
    print(f"✓ 已写: {out}")
    for i, it in enumerate(cands, 1):
        print(f"  {i:2d}. {it['stargazers_count']:5d} {it['full_name']} — {(it.get('description') or '')[:70]}")
    if cands:
        print(f"  今日重点: {cands[0]['full_name']} (README {len(readme)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
