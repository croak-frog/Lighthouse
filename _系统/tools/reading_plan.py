#!/usr/bin/env python3
"""reading_plan.py — mynote ⑦ 每周阅读清单

用法:
    .venv/bin/python _系统/tools/reading_plan.py            # 生成当周周档
    .venv/bin/python _系统/tools/reading_plan.py --dry-run
    .venv/bin/python _系统/tools/reading_plan.py --week 2026-W52

规则(见 _系统/_工作流.md ⑦):
  - 筛: 状态=待阅 且 推荐指数 ≥4 星
  - 选: 5 星优先;4 星按主题均衡(round-robin);每周最多 10 条
  - 每篇一句推荐理由(_系统/阅读计划/_reasons.json;缺省用素材描述)
  - 周档: _系统/阅读计划/YYYY-Www.md;标「连续第 N 次推荐」
  - 连续 ≥3 周仍待阅 → 在周档「三次降级」区提示用户裁决(不入库 / 清出)
  - **不改素材库状态列**(⑦ 管「读什么」,⑪ 管「入什么」)
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

VAULT = next(p for p in Path(__file__).resolve().parents if (p / "20_知识库").is_dir())
KB = VAULT / "20_知识库"
OUT = VAULT / "_系统" / "阅读计划"
STATE = OUT / "_state.json"
REASONS = OUT / "_reasons.json"
LIMIT = 10


def parse_rows():
    rows = []
    for tbl in sorted(KB.glob("*/*/_素材库.md")):
        topic = tbl.parent.name
        cat = tbl.parent.parent.name
        for i, line in enumerate(tbl.read_text(encoding="utf-8").splitlines(), 1):
            if not line.startswith("|"):
                continue
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
            if cells[0] == "子主题" or set(cells[0]) <= set("-: "):
                continue
            if len(cells) < 9:
                continue
            m = re.match(r"\[(.*)\]\((.*)\)", cells[1])
            if not m:
                continue
            rows.append({
                "title": m.group(1), "url": m.group(2),
                "topic": topic, "category": cat,
                "date": cells[4], "desc": cells[5],
                "stars": cells[6].count("★"), "status": cells[7],
                "table": tbl,
            })
    return rows


def prev_week(w):
    y, n = w.split("-W")
    d = date.fromisocalendar(int(y), int(n), 1) - timedelta(days=7)
    i = d.isocalendar()
    return f"{i.year}-W{i.week:02d}"


def chain_len(weeks, w):
    n = 0
    cur = w
    while cur in weeks:
        n += 1
        cur = prev_week(cur)
    return n


def load_json(p, default):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return default


def run(week=None, dry=False):
    today = date.today()
    if not week:
        iso = today.isocalendar()
        week = f"{iso.year}-W{iso.week:02d}"
    state = load_json(STATE, {"items": {}})
    items = state.setdefault("items", {})
    reasons = load_json(REASONS, {})

    cands = [r for r in parse_rows() if r["status"] == "待阅" and r["stars"] >= 4]

    def weeks_of(u):
        return set((items.get(u) or {}).get("weeks", []))

    def count_if_this_week(u):
        wks = weeks_of(u)
        if week in wks:
            return chain_len(wks, week)
        return chain_len(wks, prev_week(week)) + 1

    five = sorted([c for c in cands if c["stars"] == 5], key=lambda c: c["date"], reverse=True)
    four = [c for c in cands if c["stars"] == 4]
    by_topic = defaultdict(list)
    for c in four:
        by_topic[c["topic"]].append(c)
    for v in by_topic.values():
        v.sort(key=lambda c: c["date"], reverse=True)

    picked = five[:LIMIT]
    while len(picked) < LIMIT and any(by_topic.values()):
        for t in list(by_topic):
            if by_topic[t]:
                picked.append(by_topic[t].pop(0))
            if len(picked) >= LIMIT:
                break
    picked_urls = {c["url"] for c in picked}
    rest = [c for c in cands if c["url"] not in picked_urls]

    downgrade = []
    for c in picked:
        n = count_if_this_week(c["url"])
        c["count"] = n
        c["reason"] = reasons.get(c["url"]) or c["desc"]
        if n >= 3:
            downgrade.append(c)

    lines = [f"# 阅读计划 · {week}", "",
             f"> 生成:{today.isoformat()} · 筛选:**状态=待阅 且 推荐指数 ≥4 星**",
             f"> 候选池 {len(cands)} 条 → 本周入选 {len(picked)} 条(5 星 {len(five)} · 4 星 {len(four)}) · 顺延 {len(rest)} 条",
             "> 规则:5 星优先 + 4 星按主题均衡;每篇一句理由;标「连续第 N 次推荐」",
             "> ⑦ 不改素材库状态列——⑦ 管「读什么」,⑪ 管「入什么」", "",
             "| # | 文章 | 主题 | 星 | 连续推荐 | 推荐理由 |",
             "|---:|---|---|---|---|---|"]
    for i, c in enumerate(picked, 1):
        lines.append(f"| {i} | [{c['title']}]({c['url']}) | {c['topic']} | {'★'*c['stars']} | 第 {c['count']} 次 | {c['reason']} |")
    lines += ["", "## 顺延池", ""]
    if rest:
        for c in rest:
            lines.append(f"- [{c['title']}]({c['url']}) · {c['topic']} · {'★'*c['stars']}")
    else:
        lines.append("(无)")
    lines += ["", "## 三次降级", ""]
    if downgrade:
        lines.append("以下条目已连续 ≥3 周仍在「待阅」,请裁决:**不入库**,还是**清出素材库**:")
        for c in downgrade:
            lines.append(f"- [{c['title']}]({c['url']}) · {c['topic']} · 连续第 {c['count']} 次")
    else:
        lines.append("(本周无连续 ≥3 周未阅的条目)")
    lines += ["", "---",
              "生成:`_系统/tools/reading_plan.py` · 状态:`_系统/阅读计划/_state.json`", ""]

    text = "\n".join(lines)
    print(text)
    if dry:
        return 0

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{week}.md").write_text(text, encoding="utf-8")
    # 记连续推荐周次(只为入选条目追加本周)
    for c in picked:
        rec = items.setdefault(c["url"], {"weeks": []})
        if week not in rec["weeks"]:
            rec["weeks"].append(week)
        rec["title"] = c["title"]
        rec["topic"] = c["topic"]
    state["last_run"] = today.isoformat()
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n✓ 周档: {OUT / (week + '.md')}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--week", default=None)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    return run(a.week, a.dry_run)


if __name__ == "__main__":
    sys.exit(main())
