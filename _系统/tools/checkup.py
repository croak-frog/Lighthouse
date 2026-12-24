#!/usr/bin/env python3
"""checkup.py —— mynote 全库体检(④)

用法:
    .venv/bin/python _系统/tools/checkup.py            # 生成季度报告到 20_知识库/_体检/
    .venv/bin/python _系统/tools/checkup.py --print     # 只打印,不写文件

巡检项:
    断链(wikilink + 相对 md 链接)、⏳/TODO 占位、待补标注、
    孤立笔记(无入链)、僵尸篇(git 最后提交 >60 天)、过时锚点、
    结构对账(00_目录 计数 vs 素材库实际、列数、状态、主题目录)
"""
import argparse
import re
import subprocess
import sys
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
from urllib.parse import unquote

VAULT = next(p for p in Path(__file__).resolve().parents if (p / "20_知识库").is_dir())
KB = VAULT / "20_知识库"
OUT_DIR = KB / "_体检"
STRUCT_NAMES = {"_MOC.md", "00_目录.md", "_素材库.md"}
STATUSES = {"待阅", "待入库", "已入库", "不入库"}


def _text(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def _masked(p: Path) -> str:
    """把代码块挖空(保留行号),避免把示例里的链接当真。"""
    t = _text(p)
    return re.sub(r"```.*?```", lambda m: "\n" * m.group(0).count("\n"), t, flags=re.S)


def all_md():
    return [p for p in VAULT.rglob("*.md")
            if ".venv" not in p.parts and ".hf_cache" not in p.parts]


def content_md():
    """20_知识库 下的内容 md(不含 _体检/README.md)"""
    return [p for p in KB.rglob("*.md") if "_体检" not in p.parts]


def note_md():
    return [p for p in content_md() if p.name not in STRUCT_NAMES]


def _resolve_wiki(src: Path, target: str, stems: dict, allpaths: set):
    """返回解析到的 path 或 None。"""
    t = target.strip()
    if not t:
        return None
    t = unquote(t)
    cands = []
    for suffix in ("", ".md"):
        cands.append((src.parent / (t + suffix)))
        cands.append((VAULT / (t + suffix)))
    for c in cands:
        try:
            c = c.resolve()
        except OSError:
            continue
        if c.exists():
            return c
    # Obsidian 可只用文件名
    stem = Path(t).stem
    v = stems.get(stem)
    if v:
        return v[0]
    return None


def scan_links():
    files = content_md() + [p for p in (VAULT / "总索引.md", VAULT / "README.md",
                                        VAULT / "分类体系规划.md",
                                        VAULT / "_系统" / "_工作流.md") if p.exists()]
    docs = all_md()
    stems = defaultdict(list)
    for p in docs:
        stems[p.stem].append(p)
    allpaths = {p.resolve() for p in docs}
    broken = []
    inbound = defaultdict(set)
    counts = 0
    for f in files:
        t = _masked(f)
        for i, line in enumerate(t.split("\n"), 1):
            for m in re.finditer(r"\[\[([^\]\n]+)\]\]", line):
                inner = m.group(1)
                target = inner.split("|", 1)[0].split("#", 1)[0].strip()
                if not target:
                    continue
                counts += 1
                r = _resolve_wiki(f, target, stems, allpaths)
                if r is None:
                    broken.append((str(f.relative_to(VAULT)), i, f"[[{inner}]]", "wikilink"))
                elif r != f.resolve():
                    inbound[r].add(f)
            for m in re.finditer(r"!?\[[^\]\n]*\]\(([^)\n]+)\)", line):
                raw = m.group(1).strip().split()[0].strip("<>")
                if raw.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                path = unquote(raw.split("#")[0])
                if not path:
                    continue
                counts += 1
                rp = (f.parent / path).resolve()
                if rp.exists():
                    if rp != f.resolve():
                        inbound[rp].add(f)
                else:
                    broken.append((str(f.relative_to(VAULT)), i, raw, "mdlink"))
    return broken, inbound, counts


def scan_placeholders():
    hits = {"todo": [], "待补": [], "待建": [], "待积累": []}
    for f in content_md():
        for i, line in enumerate(_text(f).splitlines(), 1):
            if "⏳" in line or "TODO" in line:
                hits["todo"].append((str(f.relative_to(VAULT)), i, line.strip()[:120]))
            if "待补" in line:
                hits["待补"].append((str(f.relative_to(VAULT)), i, line.strip()[:120]))
            if "待建" in line:
                hits["待建"].append((str(f.relative_to(VAULT)), i, line.strip()[:120]))
            if "待积累" in line:
                hits["待积累"].append((str(f.relative_to(VAULT)), i, line.strip()[:120]))
    return hits


def last_commit_ts(path: Path):
    try:
        r = subprocess.run(["git", "-C", str(VAULT), "log", "-1", "--format=%ct", "--",
                            str(path.relative_to(VAULT))],
                           capture_output=True, text=True, timeout=20)
        s = r.stdout.strip()
        return int(s) if s else None
    except Exception:  # noqa: BLE001
        return None


def scan_zombies():
    now = datetime.now().timestamp()
    out = []
    for f in note_md():
        ts = last_commit_ts(f)
        if ts is None:
            out.append((str(f.relative_to(VAULT)), "无 git 记录"))
        elif (now - ts) / 86400 > 60:
            out.append((str(f.relative_to(VAULT)), f"{int((now-ts)/86400)} 天"))
    return out


def scan_old_anchors():
    out = []
    for f in note_md():
        t = _text(f)
        years = [int(y) for y in re.findall(r"(?<!\d)(20\d{2})(?!\d)", t)]
        if years and max(years) <= 2024 and not re.search(r"2025|2026", t):
            out.append(str(f.relative_to(VAULT)))
    return out


def parse_material_rows(tbl: Path):
    """返回 [dict(cells, line)];规整后 cells 长度应为 9。"""
    rows = []
    for i, line in enumerate(_text(tbl).splitlines(), 1):
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        if cells and cells[0] in ("子主题",) or (cells and set(cells[0]) <= set("-: ")):
            continue
        rows.append({"line": i, "cells": cells})
    return rows


def scan_structure():
    """返回 (issues, stats)."""
    issues = []
    stats = {"cats": 0, "themes": 0, "rows": 0, "status": defaultdict(int), "notes": len(note_md())}
    listed_themes = set()
    actual_themes = set()
    for cat in sorted(d for d in KB.iterdir() if d.is_dir() and d.name != "_体检"):
        stats["cats"] += 1
        for need in ("00_目录.md", "_MOC.md"):
            if not (cat / need).exists():
                issues.append(f"{cat.name}/ 缺 {need}")
        tbls = {}
        for theme in sorted(d for d in cat.iterdir() if d.is_dir() and not d.name.startswith("_")):
            stats["themes"] += 1
            actual_themes.add(theme.name)
            tb = theme / "_素材库.md"
            if not tb.exists():
                issues.append(f"{theme.relative_to(VAULT)} 缺 _素材库.md")
                continue
            rows = parse_material_rows(tb)
            tbls[theme.name] = rows
            for r in rows:
                stats["rows"] += 1
                c = r["cells"]
                if len(c) != 9:
                    issues.append(f"{tb.relative_to(VAULT)}:{r['line']} 列数={len(c)} 应为 9")
                    continue
                st = c[7]
                stats["status"][st] += 1
                if st not in STATUSES:
                    issues.append(f"{tb.relative_to(VAULT)}:{r['line']} 非法状态 {st!r}")
                if st == "已入库":
                    mm = re.search(r"\]\(([^)]+)\)", c[1])
                    tgt = mm.group(1) if mm else ""
                    if not tgt or not (tb.parent / tgt).exists():
                        issues.append(f"{tb.relative_to(VAULT)}:{r['line']} 已入库但链接不可达: {tgt}")
        # 00_目录 对账
        dpath = cat / "00_目录.md"
        if dpath.exists():
            for i, line in enumerate(_text(dpath).splitlines(), 1):
                if not line.startswith("|"):
                    continue
                c = [x.strip() for x in line.strip().strip("|").split("|")]
                if len(c) < 4 or "主题" in c[0] or set(c[0]) <= set("-: "):
                    continue
                name, cnt, pend = c[0], c[1], c[2]
                if name == "(待建)":
                    continue
                listed_themes.add(name)
                rows = tbls.get(name)
                if rows is None:
                    issues.append(f"{dpath.relative_to(VAULT)}:{i} 目录登记了 {name} 但无素材表")
                    continue
                try:
                    if int(cnt) != len(rows):
                        issues.append(f"{dpath.relative_to(VAULT)}:{i} {name} 素材条数={cnt} 实际 {len(rows)}")
                except ValueError:
                    pass
                real_pend = sum(1 for r in rows if len(r["cells"]) >= 8 and r["cells"][7] == "待入库")
                if pend.isdigit() and int(pend) != real_pend:
                    issues.append(f"{dpath.relative_to(VAULT)}:{i} {name} 待入库={pend} 实际 {real_pend}")
        # 目录登记的主题 vs 实际目录
        for tn in tbls:
            if tn not in listed_themes:
                issues.append(f"{cat.name}/{tn} 有主题目录但 00_目录.md 里没登记")
    return issues, stats


def build_report():
    broken, inbound, nlinks = scan_links()
    ph = scan_placeholders()
    zombies = scan_zombies()
    old = scan_old_anchors()
    issues, stats = scan_structure()

    isolated = []
    for n in note_md():
        if not any(x != n.resolve() for x in inbound.get(n.resolve(), set())):
            isolated.append(str(n.relative_to(VAULT)))

    # MOC 状态里「待阅素材 N 篇」对账
    for p in KB.glob("*/_MOC.md"):
        m = re.search(r"待阅素材\s*(\d+)\s*篇", _text(p))
        if m:
            real = sum(1 for tb in p.parent.glob("*/_素材库.md")
                       for r in parse_material_rows(tb)
                       if len(r["cells"]) >= 8 and r["cells"][7] == "待阅")
            if int(m.group(1)) != real:
                issues.append(f"{p.relative_to(VAULT)} MOC 写「待阅素材 {m.group(1)} 篇」实际 {real}")

    pending_soft = len(ph["todo"]) + len(ph["待补"]) + len(ph["待建"]) + len(ph["待积累"])
    all_clear = not (broken or isolated or zombies or old or issues)
    return {
        "broken": broken, "nlinks": nlinks, "ph": ph, "zombies": zombies,
        "old": old, "issues": issues, "stats": stats, "isolated": isolated,
        "pending_soft": pending_soft, "all_clear": all_clear,
    }


def render(r: dict) -> str:
    d = date.today()
    q = f"{d.year}-Q{(d.month-1)//3+1}"
    s = r["stats"]
    st = s["status"]
    lines = [
        f"# {q} · 知识库体检报告", "",
        f"> 巡检日期:{d.isoformat()}",
        f"> 范围:`20_知识库/` 共 {len(content_md())} 个 md(知识篇 {s['notes']} 篇 · 大类 {s['cats']} 个 · 主题 {s['themes']} 个)",
        f"> 方法:`_系统/tools/checkup.py` — 链接解析 + 文本扫描 + `git log` 僵尸判定 + `00_目录` 对账",
        "> 报告由体检脚本生成;命令与原始数字见文末「自证输出」。",
        "",
        "## 结论摘要", "",
        "| 指标 | 结果 | 判定 |",
        "|---|---:|---|",
        f"| 知识篇 | {s['notes']} | — |",
        f"| 素材行 | {s['rows']}(待阅 {st.get('待阅',0)} · 已入库 {st.get('已入库',0)} · 待入库 {st.get('待入库',0)} · 不入库 {st.get('不入库',0)}) | — |",
        f"| 断链(链接引用 {r['nlinks']} 次) | {len(r['broken'])} | {'✅' if not r['broken'] else '⚠'} |",
        f"| ⏳/TODO 占位 | {len(r['ph']['todo'])} | {'✅' if not r['ph']['todo'] else '⚠'} |",
        f"| 待补标注 | {len(r['ph']['待补'])} | {'✅' if not r['ph']['待补'] else '⚠'} |",
        f"| 孤立笔记 | {len(r['isolated'])} | {'✅' if not r['isolated'] else '⚠'} |",
        f"| 僵尸篇(>60 天) | {len(r['zombies'])} | {'✅' if not r['zombies'] else '⚠'} |",
        f"| 过时锚点 | {len(r['old'])} | {'✅' if not r['old'] else '⚠'} |",
        f"| 结构问题 | {len(r['issues'])} | {'✅' if not r['issues'] else '⚠'} |",
        f"| 空大类占位 (待建) | {len(r['ph']['待建'])} 处 | 提示 |",
        f"| MOC 待积累 | {len(r['ph']['待积累'])} 处 | 提示 |",
        "",
    ]

    lines += ["## 发现问题(一行一议,待你裁决)", ""]
    if r["issues"] or r["broken"] or r["isolated"] or r["zombies"] or r["old"]:
        n = 0
        for b in r["broken"]:
            n += 1
            lines.append(f"{n}. ⚠ 断链 `{b[0]}:{b[1]}` → `{b[2]}`({b[3]})")
        for x in r["isolated"]:
            n += 1
            lines.append(f"{n}. ⚠ 孤立笔记(无入链):`{x}`")
        for x in r["zombies"]:
            n += 1
            lines.append(f"{n}. ⚠ 僵尸篇:`{x[0]}`({x[1]})")
        for x in r["old"]:
            n += 1
            lines.append(f"{n}. ⚠ 过时锚点:`{x}`")
        for x in r["issues"]:
            n += 1
            lines.append(f"{n}. ⚠ {x}")
    else:
        lines.append("(本次未发现断链 / 孤立 / 僵尸 / 过时锚点 / 结构问题)")
    lines.append("")

    lines += ["## 非问题提示(不算结构债)", ""]
    if r["ph"]["待建"]:
        lines.append(f"- `(待建)` 占位 {len(r['ph']['待建'])} 处:空大类还没建主题(正常,等有素材再建)。")
        for x in r["ph"]["待建"]:
            lines.append(f"  - `{x[0]}:{x[1]}`")
    if r["ph"]["待积累"]:
        lines.append(f"- `待积累` {len(r['ph']['待积累'])} 处:空大类的 MOC 共识/分歧/推荐顺序还没内容(正常)。")
    if not r["ph"]["待建"] and not r["ph"]["待积累"]:
        lines.append("- 无")
    lines.append("")

    lines += ["## 结构对账", "",
              f"- 大类: {s['cats']} · 主题: {s['themes']} · 素材行: {s['rows']} · 知识篇: {s['notes']}",
              f"- 状态分布: " + ", ".join(f"{k} {v}" for k, v in st.items()),
              "- 00_目录 的「素材条数 / 待入库」与素材表实际逐项对账(见上「结构问题」)",
              ""]

    lines += ["## 自证输出", "",
              "```",
              "$ cd mynote && .venv/bin/python _系统/tools/checkup.py --print",
              f"links scanned: {r['nlinks']}  broken: {len(r['broken'])}",
              f"placeholders: todo={len(r['ph']['todo'])} 待补={len(r['ph']['待补'])} 待建={len(r['ph']['待建'])} 待积累={len(r['ph']['待积累'])}",
              f"isolated: {len(r['isolated'])}  zombies: {len(r['zombies'])}  old_anchor: {len(r['old'])}  structure_issues: {len(r['issues'])}",
              "```",
              ""]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--print", action="store_true", help="只打印不写文件")
    a = ap.parse_args()
    r = build_report()
    txt = render(r)
    if a.print:
        print(txt)
        return 0
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    d = date.today()
    q = f"{d.year}-Q{(d.month-1)//3+1}"
    out = OUT_DIR / f"{q}-体检报告.md"
    out.write_text(txt, encoding="utf-8")
    print(f"✓ 体检报告已写入: {out.relative_to(VAULT)}")
    print(f"  断链 {len(r['broken'])} · 孤立 {len(r['isolated'])} · 僵尸 {len(r['zombies'])} · 过时锚点 {len(r['old'])} · 结构问题 {len(r['issues'])}")
    for x in r["issues"]:
        print("  ⚠", x)
    return 0


if __name__ == "__main__":
    sys.exit(main())
