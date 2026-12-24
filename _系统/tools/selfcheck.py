#!/usr/bin/env python3
"""selfcheck.py — 每轮收尾的快速自检(只读,不写报告)

用法:
    .venv/bin/python _系统/tools/selfcheck.py

复用 checkup.build_report(),只判断「硬伤」:
  断链 / 孤立笔记 / 僵尸篇 / 过时锚点 / 结构对账问题
有硬伤 → exit 1;否则 exit 0。

收尾自检(每次写操作后、commit 前跑):
  .venv/bin/python _系统/tools/selfcheck.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from checkup import build_report  # noqa: E402


def main():
    r = build_report()
    hard = (len(r["broken"]) + len(r["isolated"]) + len(r["zombies"])
            + len(r["old"]) + len(r["issues"]))
    print("selfcheck: "
          f"断链 {len(r['broken'])} · 孤立 {len(r['isolated'])} · 僵尸 {len(r['zombies'])} · "
          f"过时锚点 {len(r['old'])} · 结构问题 {len(r['issues'])} "
          f"· 占位提示 todo {len(r['ph']['todo'])}/待补 {len(r['ph']['待补'])}")
    for label, key in (("断链", "broken"), ("孤立", "isolated"), ("僵尸", "zombies"),
                       ("过时锚点", "old"), ("结构", "issues")):
        for x in r[key][:20]:
            print(f"  ⚠ {label}: {x}")
    if hard:
        print(f"\n✗ 有 {hard} 处硬伤,先修再 commit")
        return 1
    print("✓ 无硬伤,可以 commit")
    return 0


if __name__ == "__main__":
    sys.exit(main())
