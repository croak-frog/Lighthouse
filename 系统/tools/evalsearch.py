#!/usr/bin/env python3
"""evalsearch.py — 检索评测(基线)

用法:
    .venv/bin/python 系统/tools/evalsearch.py            # 跑评测, 写报告
    .venv/bin/python 系统/tools/evalsearch.py -k 5 --verbose
    .venv/bin/python 系统/tools/evalsearch.py --no-write

评测集: 系统/评测/检索评测.jsonl  (每行 {"id":1,"q":"...","expect":["路径子串",...]})
指标(文件级): Hit@1 / Hit@5 / MRR  —— 把每文件取最高 cos, 再去重排名
"""
import argparse
import json
import sqlite3
import time
from pathlib import Path

import numpy as np

from search import BM25Index, rrf_scores

VAULT = next(p for p in Path(__file__).resolve().parents if (p / "20知识库").is_dir())
DB = VAULT / ".searchindex.db"
QA = VAULT / "系统" / "评测" / "检索评测.jsonl"
OUT = VAULT / "系统" / "评测" / "检索评测报告.md"
MODEL = "BAAI/bge-small-zh-v1.5"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-k", type=int, default=5)
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--no-write", action="store_true")
    ap.add_argument("--mode", choices=["dense", "bm25", "hybrid"], default="dense")
    a = ap.parse_args()

    qs = [json.loads(l) for l in QA.read_text(encoding="utf-8").splitlines() if l.strip()]
    con = sqlite3.connect(DB)
    rows = con.execute("SELECT file, heading, text, vec FROM chunks").fetchall()
    files = [r[0] for r in rows]
    mat = np.stack([np.frombuffer(r[3], dtype="float32") for r in rows])
    norms = np.linalg.norm(mat, axis=1)
    norms[norms == 0] = 1
    bm = BM25Index([r[2] for r in rows]) if a.mode != "dense" else None

    from fastembed import TextEmbedding  # noqa: PLC0415
    model = TextEmbedding(MODEL, cache_dir=str(VAULT / ".hfcache"))
    t0 = time.time()

    hit1 = hitk = 0
    rr_sum = 0.0
    misses = []
    for q in qs:
        qv = next(iter(model.query_embed([q["q"]]))).astype("float32")
        dense = mat @ qv / (norms * (np.linalg.norm(qv) or 1e-9))
        if a.mode == "dense":
            sims = dense
        elif a.mode == "bm25":
            sims = np.array(bm.scores(q["q"]), dtype="float32")
        else:
            sims = np.array(rrf_scores(dense.tolist(), bm.scores(q["q"]), wa=0.2), dtype="float32")
        # 文件级: 每文件取最高分
        best = {}
        for i, f in enumerate(files):
            s = float(sims[i])
            if f not in best or s > best[f][0]:
                best[f] = (s, i)
        order = sorted(best.items(), key=lambda kv: -kv[1][0])[:a.k]
        rank = None
        for r, (f, _) in enumerate(order, 1):
            if any(e in f for e in q["expect"]):
                rank = r
                break
        if rank == 1:
            hit1 += 1
        if rank is not None:
            hitk += 1
            rr_sum += 1.0 / rank
        if rank != 1:
            misses.append((q, rank, order[:3]))
        if a.verbose:
            top = order[0][0] if order else "—"
            print(f"[{q['id']:02d}] rank={rank or '-'} {q['q'][:50]} | top1={top[:70]}")

    n = len(qs)
    print(f"\n检索评测[{a.mode}] · {n} 条 query · k={a.k} · {time.time()-t0:.1f}s")
    print(f"Hit@1 = {hit1}/{n} = {hit1/n:.1%}")
    print(f"Hit@{a.k} = {hitk}/{n} = {hitk/n:.1%}")
    print(f"MRR   = {rr_sum/n:.3f}")
    print(f"未排第1: {len(misses)} 条")

    lines = ["# 检索评测报告 · " + a.mode, "",
             f"> 生成:{time.strftime('%Y-%m-%d %H:%M:%S')} · 评测集 `系统/评测/检索评测.jsonl` · k={a.k} · mode={a.mode}",
             f"> 索引:{len(files)} 个块 · 文件级(每文件最高 cos 去重)", "",
             "| 指标 | 值 |", "|---|---|",
             f"| 查询数 | {n} |",
             f"| Hit@1 | {hit1}/{n} = {hit1/n:.1%} |",
             f"| Hit@{a.k} | {hitk}/{n} = {hitk/n:.1%} |",
             f"| MRR | {rr_sum/n:.3f} |", "",
             "## 未排第 1 的 query", "",
             "| # | query | 期望 | 首次命中 rank | top1(实际) |",
             "|---:|---|---|---:|---|"]
    for q, rank, order in misses:
        exp = ", ".join(e.split("/")[-1] for e in q["expect"])
        top = order[0][0].split("/")[-1] if order else "—"
        lines.append(f"| {q['id']} | {q['q']} | {exp} | {rank or 'miss'} | {top} |")
    lines += ["", "## 评测集说明", "",
              "- 一条 query 若命中 `expect` 里任一文件即算 hit。",
              "- 文件级指标: 先取每个文件所有 chunk 的最高相似度, 再排名。",
              "- 建这套评测是为了: 改 chunk/embedding/检索参数前后可对比。", ""]
    if not a.no_write:
        outp = OUT if a.mode == "dense" else OUT.with_name(f"检索评测报告-{a.mode}.md")
        outp.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("报告:", outp)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
