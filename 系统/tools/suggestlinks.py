#!/usr/bin/env python3
"""suggestlinks.py — 自动双链 / MOC 建议(只读)

用法:
    .venv/bin/python 系统/tools/suggestlinks.py              # 生成建议报告
    .venv/bin/python 系统/tools/suggestlinks.py --no-write   # 只打印
    .venv/bin/python 系统/tools/suggestlinks.py --min-sim 0.8

依据:
  - 知识篇的 chunk 向量平均 → 文档级余弦相似度(来自 .searchindex.db)
  - 现有 wikilink(支持 markdown 表格里的 \\| 转义)
  - 找出「相似却没链 / 只单向链 / 两边都缺」的 pair, 按相似度倒序给建议
  - 顺带检查每篇是否被所在大类 MOC 收录
产物: 系统/双链建议/YYYY-MM-DD-双链建议.md
原则: 只给建议,不改知识树(写入知识篇必须走「更新知识库」并人工裁决)
"""
import argparse
import re
import sqlite3
import time
from pathlib import Path

import numpy as np

VAULT = next(p for p in Path(__file__).resolve().parents if (p / "20知识库").is_dir())
DB = VAULT / ".searchindex.db"
OUTDIR = VAULT / "系统" / "双链建议"
WIKILINK = re.compile(r"\[\[([^\]]+)\]\]")
SKIP_NAMES = {"MOC.md", "00目录.md", "素材库.md"}


def is_knowledge_note(p: Path) -> bool:
    if p.name in SKIP_NAMES:
        return False
    if "体检" in p.parts:
        return False
    return bool(re.match(r"^\d", p.name))     # 知识篇以序号开头, 如 001Claude-Code工作流.md


def link_targets(text: str) -> set:
    """解析 wikilink, 返回规范化的目标(相对路径去 .md; 或原样短名)。"""
    out = set()
    for m in WIKILINK.findall(text):
        t = m.replace("\\|", "|").split("|")[0].split("#")[0].strip()
        if t.endswith(".md"):
            t = t[:-3]
        if t:
            out.add(t)
    return out


def links_to(text: str, keys) -> set:
    """text 里指向 keys 中哪些文档(支持完整相对路径/短名/suffix)。"""
    stems = {Path(k).name: k for k in keys}
    out = set()
    for t in link_targets(text):
        if t in keys:
            out.add(t)
        elif t in stems:
            out.add(stems[t])
        else:
            hits = [k for k in keys if k.endswith("/" + t) or k.endswith(t)]
            if len(hits) == 1:
                out.add(hits[0])
    return out


def parse_tags(text: str) -> set:
    m = re.search(r"^tags:\s*\n((?:\s+-.*\n?)*)", text, re.M)
    if not m:
        return set()
    return {ln.strip()[2:].strip() for ln in m.group(1).splitlines() if ln.strip().startswith("-")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-sim", type=float, default=0.75)
    ap.add_argument("--no-write", action="store_true")
    a = ap.parse_args()

    docs = sorted(p for p in (VAULT / "20知识库").rglob("*.md") if is_knowledge_note(p))
    keys = [str(p.relative_to(VAULT)).replace("\\", "/")[:-3] for p in docs]
    if not docs:
        print("没有知识篇"); return 1
    con = sqlite3.connect(DB)
    rows = con.execute("SELECT file, heading, text, vec FROM chunks").fetchall()
    by_file = {k: [] for k in keys}
    for r in rows:
        f = r[0][:-3] if r[0].endswith(".md") else r[0]
        if f in by_file:
            by_file[f].append(r)
    V = {}
    for k, rs in by_file.items():
        if rs:
            V[k] = np.stack([np.frombuffer(r[3], dtype="float32") for r in rs])
    missing = [k for k in keys if k not in V]
    if missing:
        print("⚠ 这些知识篇未进索引, 请先运行 search.py --index:", missing)

    texts = {k: (VAULT / (k + ".md")).read_text(encoding="utf-8") for k in keys}
    outlinks = {k: links_to(texts[k], keys) for k in keys}
    tags = {k: parse_tags(texts[k]) for k in keys}

    def sim(u, v):
        vu = V[u].mean(axis=0); vv = V[v].mean(axis=0)
        d = float(np.linalg.norm(vu) * np.linalg.norm(vv)) or 1.0
        return float(vu @ vv / d)

    def evidence(u, v):
        """最相近的 chunk 对 → (cos, u标题, v标题)。"""
        S = V[u] @ V[v].T
        i, j = np.unravel_index(int(np.argmax(S)), S.shape)
        return float(S[i, j]), by_file[u][i][1], by_file[v][j][1]

    suggestions = []   # (sim, src, dst, why, uhead, vhead)
    for i, u in enumerate(keys):
        for v in keys[i + 1:]:
            if u not in V or v not in V:
                continue
            s = sim(u, v)
            if s < a.min_sim:
                continue
            u2v = v in outlinks[u]
            v2u = u in outlinks[v]
            if u2v and v2u:
                continue
            sc, hu, hv = evidence(u, v)
            if not u2v:
                why = "反向已链" if v2u else "两边都缺"
                suggestions.append((s, u, v, why, hu, hv, sc))
            if not v2u:
                why = "反向已链" if u2v else "两边都缺"
                suggestions.append((s, v, u, why, hv, hu, sc))
    suggestions.sort(key=lambda x: -x[0])

    # MOC 收录检查: 每篇是否出现在所在大类的 MOC.md 里
    moc_issues = []
    mocs = {}
    for k in keys:
        cat = Path(k).parts[1] if len(Path(k).parts) > 2 else ""
        moc = VAULT / "20知识库" / cat / "MOC.md"
        if not moc.exists():
            continue
        if moc not in mocs:
            mocs[moc] = links_to(moc.read_text(encoding="utf-8"), keys)
        if k not in mocs[moc]:
            moc_issues.append((k, str(moc.relative_to(VAULT))))

    def wl(k, table=False):
        sep = "\\|" if table else "|"
        return f"[[{k}{sep}{Path(k).stem}]]"

    now = time.strftime("%Y-%m-%d %H:%M")
    lines = [
        f"# 双链 + MOC 建议 · {time.strftime('%Y-%m-%d')}",
        "",
        f"> 生成 {now} · 知识篇 {len(docs)} 篇 · 语义阈值 {a.min_sim}",
        "> **只读建议,未改知识树。** 采纳前请人工核对; 写入知识篇要走「更新知识库」。",
        "> 相似度 = 该篇所有 chunk 向量平均后的文档级余弦; 依据行是最相近的两个 chunk 标题。",
        "",
        f"## 一、缺失双链 ({len(suggestions)} 条)",
        "",
    ]
    if suggestions:
        lines += ["| # | 补在哪篇 | → 链到 | 相似度 | 状态 | 依据(最相近段落) |",
                  "|---:|---|---|---:|---|---|"]
        for i, (s, u, v, why, hu, hv, sc) in enumerate(suggestions, 1):
            ev = f"`{hu[:36]}` ↔ `{hv[:36]}`"
            lines.append(f"| {i} | {wl(u, True)} | {wl(v, True)} | {s:.3f} | {why} | {ev} |")
    else:
        lines.append("没有达到阈值的缺失双链。")

    lines += ["", "## 二、MOC 收录", ""]
    if moc_issues:
        lines += ["| 知识篇 | 未收录进 MOC |", "|---|---|"]
        for k, m in moc_issues:
            lines.append(f"| {wl(k, True)} | `{m}` |")
    else:
        lines.append("所有知识篇都被所在大类的 MOC 收录。")

    # tags 交集提示(有才列)
    tag_hits = []
    for i, u in enumerate(keys):
        for v in keys[i + 1:]:
            inter = tags[u] & tags[v]
            if inter:
                tag_hits.append((u, v, sorted(inter)))
    if tag_hits:
        lines += ["", "## 三、共同 tag(便于人工判断)", ""]
        for u, v, inter in tag_hits:
            lines.append(f"- {wl(u)} ↔ {wl(v)}: {', '.join(inter)}")

    text = "\n".join(lines) + "\n"
    if a.no_write:
        print(text)
        return 0
    OUTDIR.mkdir(parents=True, exist_ok=True)
    outp = OUTDIR / f"{time.strftime('%Y-%m-%d')}-双链建议.md"
    outp.write_text(text, encoding="utf-8")
    print(f"双链建议: {len(suggestions)} 条 · MOC 缺漏 {len(moc_issues)} 条")
    for i, (s, u, v, why, *_rest) in enumerate(suggestions, 1):
        print(f"  [{i}] {s:.3f} {why} {Path(u).name} → {Path(v).name}")
    print("报告:", outp)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
