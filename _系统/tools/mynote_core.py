#!/usr/bin/env python3
"""mynote_core.py — mynote 的共享数据访问层(单一事实源)

各工具共用:
  - VAULT 定位(向上找 20_知识库/)
  - 素材表解析(九列)  parse_material_rows / all_material_rows
  - 文件清单 helpers
"""
import re
from pathlib import Path

STATUSES = ("待阅", "待入库", "已入库", "不入库")
STRUCT_NAMES = {"_MOC.md", "00_目录.md", "_素材库.md"}


def find_vault(start=None) -> Path:
    p = Path(start or __file__).resolve()
    for q in [p, *p.parents]:
        if (q / "20_知识库").is_dir():
            return q
    raise RuntimeError("找不到 mynote vault(含 20_知识库 的目录)")


VAULT = find_vault()
KB = VAULT / "20_知识库"


def split_cells(line: str):
    """按 | 切单元格,尊重转义 \\|。"""
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def parse_material_rows(tbl: Path):
    """解析一张 _素材库.md → list[dict]。

    每行 dict: line, cells(原样), category, topic, title, url, date,
               desc, stars, status, note, table
    坏行(len(cells)!=9)也会返回,由 checkup 报出来。
    """
    rows = []
    tbl = Path(tbl)
    try:
        text = tbl.read_text(encoding="utf-8")
    except OSError:
        return rows
    for i, line in enumerate(text.splitlines(), 1):
        if not line.startswith("|"):
            continue
        cells = split_cells(line)
        if not cells:
            continue
        if cells[0] == "子主题" or set(cells[0]) <= set("-: "):
            continue
        m = re.match(r"\[(.*)\]\((.*)\)", cells[1]) if len(cells) > 1 else None
        rows.append({
            "line": i,
            "cells": cells,
            "category": tbl.parent.parent.name,
            "topic": tbl.parent.name,
            "title": m.group(1) if m else (cells[1] if len(cells) > 1 else ""),
            "url": m.group(2) if m else "",
            "date": cells[4] if len(cells) > 4 else "",
            "desc": cells[5] if len(cells) > 5 else "",
            "stars": cells[6].count("★") if len(cells) > 6 else 0,
            "status": cells[7] if len(cells) > 7 else "",
            "note": cells[8] if len(cells) > 8 else "",
            "table": tbl,
        })
    return rows


def material_tables():
    return sorted(KB.glob("*/*/_素材库.md"))


def all_material_rows():
    out = []
    for tbl in material_tables():
        out.extend(parse_material_rows(tbl))
    return out


def content_md():
    """20_知识库 下的内容 md(不含 _体检/)"""
    return [p for p in KB.rglob("*.md") if "_体检" not in p.parts]


def note_md():
    return [p for p in content_md() if p.name not in STRUCT_NAMES]
