#!/usr/bin/env python3
"""importnotion.py — 把 Notion Markdown & CSV 导出整理进 Obsidian

用法:
    .venv/bin/python 系统/tools/importnotion.py <export.zip> [--dest Notion导出] [--dry-run]

做什么:
  1. 解压 Notion 导出(处理没带 UTF-8 标志位的中文文件名)
  2. 文件名去掉 Notion 的 32 位哈希；`_` → `-`（全库命名约定）
  3. 保留原目录层级；页面内部链接 `[x](Page%20<hash>.md)` → Obsidian wikilink
  4. 附件链接按新路径重写；`<aside>` → `> [!note]` callout
  5. 不动正文事实；只做搬运 + 链接/格式转换
  6. 写入顶层 `Notion导出/`（不进 `20知识库/`，不触发 selfcheck 的孤立/结构对账）
     —— 导入的是外部原文，不是审定后的知识篇。

输出: 打印: 文件数 / md 数 / 重写链接数 / 未解析链接 / callout 数
"""
import argparse
import collections
import os
import posixpath
import re
import sys
import urllib.parse
import zipfile
from pathlib import Path

VAULT = next(p for p in Path(__file__).resolve().parents if (p / "20知识库").is_dir())

CODE_SPLIT = re.compile(r"(```[\s\S]*?```|~~~[\s\S]*?~~~|`[^`\n]*`)")
LINK_RE = re.compile(r"(!?)\[([^\]\n]*)\]\(([^)\n]+)\)")
ASIDE_RE = re.compile(r"<aside>\s*(.*?)\s*</aside>", re.S)
HASH_RE = re.compile(r" [0-9a-f]{32}(?=$|_)")


def decode_member(info):
    """zip 的 UTF-8 标志位经常缺失；文件名按 cp437 读出后要按 UTF-8 解。"""
    name = info.filename
    if not (info.flag_bits & 0x800):
        try:
            name = name.encode("cp437").decode("utf-8")
        except UnicodeError:
            pass
    return name


def clean_base(name: str) -> str:
    stem, ext = os.path.splitext(name)
    stem = HASH_RE.sub("", stem)
    return stem.replace("_", "-") + ext


def build_plan(z):
    """返回 old_rel -> new_rel 的映射；old_rel 是去掉导出根目录后的路径。"""
    names = []
    for info in z.infolist():
        if info.is_dir():
            continue
        n = decode_member(info)
        parts = n.split("/")
        if "__MACOSX" in parts:
            continue
        names.append(n)
    roots = {n.split("/")[0] for n in names}
    prefix = next(iter(roots)) if len(roots) == 1 else ""
    plan = {}
    used = set()
    for n in names:
        old = n.split("/", 1)[1] if prefix and n.startswith(prefix + "/") else n
        d = posixpath.dirname(old)
        base = clean_base(posixpath.basename(old))
        new = posixpath.join(d, base)
        if new in used:                    # 极少见：清理后重名 → 加 -2
            stem, ext = os.path.splitext(new)
            k = 2
            while f"{stem}-{k}{ext}" in used:
                k += 1
            new = f"{stem}-{k}{ext}"
        used.add(new)
        plan[old] = new
    return prefix, plan


def to_callout(inner: str) -> str:
    lines = inner.strip("\n").splitlines()
    while lines and not lines[0].strip():
        lines.pop(0)
    head = ""
    if lines:
        first = lines[0].strip()
        if len(first) <= 80 and not first.startswith(("#", "-", "*", ">", "|", "```")):
            head = first
            lines.pop(0)
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    out = "> [!note]" + ((" " + head) if head else "")
    if lines:
        out += "\n" + "\n".join(("> " + ln if ln.strip() else ">") for ln in lines)
    return out


def rewrite_md(text: str, old_rel: str, plan: dict, dest: str):
    """重写一个 md 文件里的相对链接；返回 (新文本, 计数)。"""
    counts = collections.Counter()
    full_md = dest + "/" + old_rel

    def repl(m):
        bang, label, raw = m.group(1), m.group(2), m.group(3).strip()
        target = raw.split()[0].strip("<>")
        if target.startswith(("http://", "https://", "mailto:", "#", "data:")):
            counts["external"] += 1
            return m.group(0)
        path_part = urllib.parse.unquote(target.partition("#")[0])
        if not path_part:
            counts["external"] += 1
            return m.group(0)
        if ":" in path_part.split("/")[0]:
            counts["external"] += 1
            return m.group(0)
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(old_rel), path_part))
        new_rel = plan.get(resolved)
        if new_rel is None:
            counts["unresolved"] += 1
            counts.setdefault("unresolved_examples", []).append(path_part[:100])
            return m.group(0)
        newfull = dest + "/" + new_rel
        if path_part.lower().endswith(".md"):
            # 页面链接 → Obsidian wikilink(用 vault 内完整路径避免同名歧义)
            display = label.strip() or posixpath.splitext(posixpath.basename(path_part))[0]
            display = display.replace("|", "｜").replace("\n", " ")
            counts["page_links"] += 1
            return f"{bang}[[{newfull[:-3]}|{display}]]"
        # 附件 / CSV → 相对 markdown 链接
        rel = posixpath.relpath(newfull, posixpath.dirname(full_md))
        counts["att_links"] += 1
        return f"{bang}[{label}]({urllib.parse.quote(rel, safe='/')})"

    # 只跳过「起点在代码内」的链接: 链接的文字里可能有行内 code(如 ![...`x1,x2`...](...)),
    # 不能按反引号切段, 否则一条图片链接会被拆成两半漏掉。
    code_spans = [(m.start(), m.end()) for m in CODE_SPLIT.finditer(text)]
    out, last = [], 0
    for m in LINK_RE.finditer(text):
        if any(a <= m.start() < b for a, b in code_spans):
            continue
        out.append(text[last:m.start()])
        out.append(repl(m))
        last = m.end()
    out.append(text[last:])
    return "".join(out), counts


WIKI_RE = re.compile(r"\[\[([^\n]*?)\]\]")   # 内容里允许单个 ](如 leetcode 数组 [[1,3],[2,6]] )


def escape_stray_wikilinks(text, dest):
    """正文里的 `[[1,3]]` 数组不是双链; 用行内 code 包起来避免 Obsidian 误渲染。
    仅保留本脚本生成的(目标以 dest/ 开头)wikilink。"""
    spans = [(m.start(), m.end()) for m in CODE_SPLIT.finditer(text)]
    out, last, n = [], 0, 0
    for m in WIKI_RE.finditer(text):
        if any(a <= m.start() < b for a, b in spans):
            continue
        inner = m.group(1)
        if inner.split("|", 1)[0].split("#", 1)[0].startswith(dest + "/"):
            continue
        out.append(text[last:m.start()]); out.append("`" + m.group(0) + "`"); last = m.end(); n += 1
    out.append(text[last:])
    return "".join(out), n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("zip_path")
    ap.add_argument("--dest", default="Notion导出")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    z = zipfile.ZipFile(a.zip_path)
    prefix, plan = build_plan(z)
    dest = a.dest.strip("/")
    print(f"→ zip: {len(z.infolist())} entries · 根: {prefix or '(无)'} · 目标: {dest}/")
    print(f"→ 去哈希/下划线后: {len(plan)} 文件")

    total = collections.Counter()
    unresolved_examples = []
    dest_dir = VAULT / dest
    if dest_dir.exists() and not a.dry_run:
        print(f"✗ 目标已存在: {dest_dir}（不覆盖；先手动确认/移除）", file=sys.stderr)
        return 2
    if not a.dry_run:
        dest_dir.mkdir(parents=True, exist_ok=True)

    for info in z.infolist():
        if info.is_dir():
            continue
        raw = decode_member(info)
        if "__MACOSX" in raw.split("/"):
            continue
        old = raw.split("/", 1)[1] if prefix and raw.startswith(prefix + "/") else raw
        new = plan[old]
        out = dest_dir / new
        if a.dry_run:
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        data = z.read(info)
        if new.lower().endswith(".md"):
            text = data.decode("utf-8-sig", "replace")
            text, c = rewrite_md(text, old, plan, dest)
            for k in ("external", "page_links", "att_links", "unresolved"):
                total[k] += c.get(k, 0)
            unresolved_examples += c.get("unresolved_examples", [])
            # 正文里的 [[1,3]] 数组不要被 Obsidian 当双链
            text, nwiki = escape_stray_wikilinks(text, dest)
            total["escaped_wiki"] += nwiki
            # Notion <aside> → Obsidian callout
            text, n = ASIDE_RE.subn(lambda m: to_callout(m.group(1)), text)
            total["asides"] += n
            out.write_text(text, encoding="utf-8")
            total["md"] += 1
        else:
            out.write_bytes(data)
            total["other"] += 1
    print("→ 写入:", dict(total))
    if unresolved_examples:
        print("→ 未解析的非外部链接(保留原样):", collections.Counter(unresolved_examples).most_common(10))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
