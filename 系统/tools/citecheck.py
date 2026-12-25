#!/usr/bin/env python3
"""citecheck.py — claim 级引用校验(只读)

用法:
    .venv/bin/python 系统/tools/citecheck.py               # 写报告
    .venv/bin/python 系统/tools/citecheck.py --no-write    # 只打印
    .venv/bin/python 系统/tools/citecheck.py --min-cos 0.5

检查什么:
  1. 行号级 claim: 知识篇里 `(L17–L18)` / `(L21、L30、L34)` / `(原文 L26)` 这类引用
     - 行号是否越界 / 起止反了
     - claim 和所引 source.md 行的语义相似度(embedding)与词覆盖
     - 低于阈值 → 列「待人工复核」
  2. 章节级引用: `第N章` 能否在 source.md 找到 `第 N 章`(容许前导零/空格)
  3. 没引用 / 找不到 source.md 的篇 → 列覆盖率缺口
产物: 系统/引用校验/YYYY-MM-DD-引用校验.md
原则: 只读报告,不改知识树。「待人工复核」≠ 已判错。
"""
import argparse
import re
import time
from pathlib import Path

import numpy as np

VAULT = next(p for p in Path(__file__).resolve().parents if (p / "20知识库").is_dir())
OUTDIR = VAULT / "系统" / "引用校验"
SKIP_NAMES = {"MOC.md", "00目录.md", "素材库.md"}
CITE_GROUP = re.compile(r"[（(]([^（）()]*?L\s*\d[^（）()]*?)[)）]")
LINE_REF = re.compile(r"L\s*(\d+)(?:\s*[–—−~\-]\s*L?\s*(\d+))?")
CHAPTER = re.compile(r"第\s*0*(\d+)\s*章")
SRC_MENTION = re.compile(r"原始素材/[^\]\)\s|`]+")


def is_note(p: Path) -> bool:
    return p.name not in SKIP_NAMES and "体检" not in p.parts and bool(re.match(r"^\d", p.name))


def find_source(text: str):
    """从知识篇里出现的 原始素材/.../source(.md) 链接定位 source.md。"""
    for m in SRC_MENTION.finditer(text):
        s = m.group(0).rstrip(".,;:")
        if s.endswith(".md"):
            s = s[:-3]
        if not s.endswith("/source"):
            continue
        p = VAULT / (s + ".md")
        if p.exists():
            return p
    return None


def clean_claim(line: str) -> str:
    """去掉引用括号与 markdown 强调, 作为 claim 文本。"""
    s = CITE_GROUP.sub(" ", line)
    s = re.sub(r"\[\[[^\]]+\]\]", " ", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"[*_`>#]", " ", s)
    return re.sub(r"\s+", " ", s).strip(" -:：")


def toks(s: str) -> set:
    return set(re.findall(r"[a-z0-9]+", s.lower())) | set(re.findall(r"[\u4e00-\u9fff]", s))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-cos", type=float, default=0.55)
    ap.add_argument("--min-cov", type=float, default=0.35)
    ap.add_argument("--no-write", action="store_true")
    a = ap.parse_args()

    docs = sorted(p for p in (VAULT / "20知识库").rglob("*.md") if is_note(p))
    infos = []
    all_claims = []
    for p in docs:
        text = p.read_text(encoding="utf-8")
        rel = str(p.relative_to(VAULT))
        src = find_source(text)
        src_lines = src.read_text(encoding="utf-8").splitlines() if src else []
        claims = []
        nspans = 0
        for i, line in enumerate(text.splitlines(), 1):
            groups = list(CITE_GROUP.finditer(line))
            if not groups:
                continue
            spans = []
            for g in groups:
                for x, y in LINE_REF.findall(g.group(1)):
                    spans.append((int(x), int(y) if y else int(x)))
            if not spans:
                continue
            nspans += len(spans)
            claim = clean_claim(line)
            ev = []
            bad = []
            for x, y in spans:
                lo, hi = min(x, y), max(x, y)
                if x > y:
                    bad.append(f"L{x}–L{y} 起始大于结束")
                if lo < 1 or hi > len(src_lines):
                    bad.append(f"L{x}–L{y} 超出 source {len(src_lines)} 行")
                    continue
                ev.append("\n".join(src_lines[lo - 1:hi]))
            claims.append({"line": i, "claim": claim, "spans": spans,
                           "evidence": "\n".join(ev), "bad": bad})
            all_claims.append((rel, i, claim))

        chapter_nums = sorted({int(x) for x in CHAPTER.findall(text)})
        missing_ch = []
        if src and chapter_nums:
            # 以 source.md 的章节标题为准(如 "# 第 01 章："), 不只做全文命中
            found = {int(x) for x in re.findall(r"^#.*?第\s*0*(\d+)\s*章", "\n".join(src_lines), re.M)}
            if not found:                       # 没有 markdown 标题时退回全文
                found = {int(x) for x in CHAPTER.findall("\n".join(src_lines))}
            missing_ch = [n for n in chapter_nums if n not in found]
        infos.append({"path": p, "rel": rel, "src": src, "src_lines": len(src_lines),
                      "claims": claims, "nspans": nspans, "chapters": chapter_nums,
                      "missing_ch": missing_ch})

    # 计算语义 + 词覆盖(只对行号 claim)
    from fastembed import TextEmbedding
    model = TextEmbedding("BAAI/bge-small-zh-v1.5", cache_dir=str(VAULT / ".hfcache")) if all_claims else None
    for info in infos:
        for c in info["claims"]:
            if not c["evidence"]:
                c["cos"] = 0.0; c["cov"] = 0.0
                continue
            v = next(iter(model.embed([c["claim"]])))
            e = next(iter(model.embed([c["evidence"]])))
            c["cos"] = float(v @ e / ((np.linalg.norm(v) or 1) * (np.linalg.norm(e) or 1)))
            tc, te = toks(c["claim"]), toks(c["evidence"])
            c["cov"] = len(tc & te) / max(1, len(tc))
            c["low"] = c["cos"] < a.min_cos or c["cov"] < a.min_cov

    total_claims = sum(len(i["claims"]) for i in infos)
    total_spans = sum(i["nspans"] for i in infos)
    total_bad = sum(1 for i in infos for c in i["claims"] if c["bad"])
    total_low = sum(1 for i in infos for c in i["claims"] if c.get("low"))
    total_miss_ch = sum(len(i["missing_ch"]) for i in infos)
    total_no_src = sum(1 for i in infos if not i["src"])

    now = time.strftime("%Y-%m-%d %H:%M")
    lines = [f"# claim 级引用校验 · {time.strftime('%Y-%m-%d')}", "",
             f"> 生成 {now} · 只读,未改知识树 · 阈值: 语义 <{a.min_cos} 或 词覆盖 <{a.min_cov} → 待人工复核",
             "> 语义=claim 与所引 source 行的 bge 余弦;词覆盖=claim 的 ASCII 词+汉字单字在引文中的占比",
             "", "## 总览", "",
             "| 知识篇 | source | 行号 claim | 引用处 | 越界/错误 | 待复核 | 章节引用 |",
             "|---|---|---:|---:|---:|---:|---|"]
    for i in infos:
        srcname = i["src"].parent.name if i["src"] else "—"
        ch = f"{len(i['chapters'])} 章" + (f" (缺 {i['missing_ch']})" if i["missing_ch"] else "")
        low = sum(1 for c in i["claims"] if c.get("low"))
        bad = sum(1 for c in i["claims"] if c["bad"])
        lines.append(f"| {i['rel']} | {srcname} | {len(i['claims'])} | {i['nspans']} | {bad} | {low} | {ch or '—'} |")
    lines += ["", f"合计: **{total_claims}** 条 claim · **{total_spans}** 处行号引用 · "
              f"越界/错误 **{total_bad}** · 缺章节 **{total_miss_ch}** · 待人工复核 **{total_low}**", ""]

    # 越界 / 缺 source / 章节缺失
    problems = []
    for i in infos:
        for c in i["claims"]:
            for b in c["bad"]:
                problems.append(f"- `{i['rel']}` 第 {c['line']} 行: {b} — `{c['claim'][:80]}`")
        if i["missing_ch"]:
            problems.append(f"- `{i['rel']}`: source 缺章节 {i['missing_ch']}")
    lines += ["## 硬错误（越界 / 缺章节）", ""]
    lines += problems or ["无。"]

    lines += ["", "## 待人工复核(词覆盖或语义偏低)", "",
              "| 篇 / 行 | claim | 引用 | cos | 词覆盖 | 所引原文开头 |",
              "|---|---|---|---:|---:|---|"]
    lows = [(i, c) for i in infos for c in i["claims"] if c.get("low")]
    if lows:
        for i, c in lows:
            sp = ", ".join(f"L{x}–L{y}" if x != y else f"L{x}" for x, y in c["spans"])
            ev = c["evidence"].replace("\n", " ")[:90].replace("|", "\\|")
            lines.append(f"| `{Path(i['rel']).name}`:{c['line']} | {c['claim'][:80]} | {sp} | "
                         f"{c['cos']:.3f} | {c['cov']:.2f} | {ev} |")
    else:
        lines.append("| — | 无 | — | — | — | — |")

    lines += ["", "## 覆盖缺口（无行号引用 / 无 source）", ""]
    none = [i for i in infos if not i["claims"]]
    if any(not i["src"] for i in infos):
        lines.append(f"- 无 source.md 链接的篇: {total_no_src} 篇（分析型清单可能本就没有原文, 无法做引文校验）")
    for i in none:
        if not i["src"]:
            lines.append(f"- `{i['rel']}`: 无 source 链接; 无逐条引用")
        elif i["chapters"]:
            lines.append(f"- `{i['rel']}`: 无行号引用; {len(i['chapters'])} 个章节号引用已按标题校验")
        else:
            lines.append(f"- `{i['rel']}`: 无行号/章节级引用（只有来源链接）")
    lines += ["", "## 怎么用", "",
              "- 看「硬错误」: 必改(行号越界/章节不存在)",
              "- 看「待人工复核」: 打开原文行号确认; 引导句/转述可能低分但不算错",
              "- claim 级引用阈值/算法改 `系统/tools/citecheck.py`; 当前仅 001Claude-Code工作流 有行号引用",
              ""]

    report = "\n".join(lines) + "\n"
    if a.no_write:
        print(report)
        return 1 if (total_bad or total_miss_ch) else 0
    OUTDIR.mkdir(parents=True, exist_ok=True)
    outp = OUTDIR / f"{time.strftime('%Y-%m-%d')}-引用校验.md"
    outp.write_text(report, encoding="utf-8")
    print(f"引用校验: {total_claims} claim · {total_spans} 引用 · 越界 {total_bad} · 缺章节 {total_miss_ch} · 待复核 {total_low}")
    print("报告:", outp)
    return 1 if (total_bad or total_miss_ch) else 0


if __name__ == "__main__":
    raise SystemExit(main())
