#!/usr/bin/env python3
"""search.py —— mynote 本地语义检索(fastembed ONNX,无 GPU、无数据库服务)

用法:
    .venv/bin/python 系统/tools/search.py --index              # 增量建索引(按 hash 复用向量)
    .venv/bin/python 系统/tools/search.py --full               # 强制全量重建
    .venv/bin/python 系统/tools/search.py "<问题>" [-k 5]      # 语义检索
    .venv/bin/python 系统/tools/search.py "<问题>" -r          # 附加 rg 关键词命中

索引范围: 20知识库/**/*.md + 根目录规格文档 + 原始素材/**/source.md
存储:      VAULT/.searchindex.db (sqlite, 向量=BLOB float32)
模型:      BAAI/bge-small-zh-v1.5 (中文友好 ~90MB, 首次运行自动下载,
           默认走 hf-mirror.com 国内镜像,可用 HF_ENDPOINT 覆盖)
"""
import argparse
import math
import os
import re
import sqlite3
import sys
import time
from collections import Counter
from pathlib import Path

os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")  # 必须在 import fastembed 前设置

# 本文件位于 mynote/系统/tools/,向上找含 20知识库 的目录即 vault 根
VAULT = next(p for p in Path(__file__).resolve().parents if (p / "20知识库").is_dir())
os.environ.setdefault("HF_HOME", str(VAULT / ".hfcache"))  # xet 下载日志/缓存也放仓库内(否则写 ~/.cache 被拒)
_DEPS = VAULT / ".deps"                                 # pip --target 自包含依赖目录
if _DEPS.is_dir() and str(_DEPS) not in sys.path:
    sys.path.insert(0, str(_DEPS))
DB = VAULT / ".searchindex.db"
MODEL = "BAAI/bge-small-zh-v1.5"
ROOT_DOCS = ["总索引.md", "分类体系规划.md", "README.md", "系统/工作流.md"]


def scan_files():
    files = []
    for pat in ("20知识库/**/*.md", "原始素材/**/source.md"):
        files += [p for p in VAULT.glob(pat) if not p.name.startswith(".")]
    files += [VAULT / d for d in ROOT_DOCS if (VAULT / d).exists()]
    return sorted(set(files))


def chunk_text(text: str):
    """按 markdown 小节切块,返回 [(heading_path, chunk)]。"""
    lines = text.split("\n")
    chunks, cur_head, buf = [], "", []
    for line in lines:
        m = None
        import re
        m = re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            if buf:
                body = "\n".join(buf).strip()
                if len(body) >= 30:
                    chunks.append((cur_head, body))
                buf = []
            level = len(m.group(1))
            title = m.group(2).strip()
            cur_head = title if level <= 2 else f"{cur_head} > {title}" if cur_head else title
        buf.append(line)
    body = "\n".join(buf).strip()
    if len(body) >= 30:
        chunks.append((cur_head, body))
    # 超长块二次切分(~900字)
    out = []
    for head, body in chunks:
        while len(body) > 900:
            cut = body.rfind("\n", 400, 900)
            cut = cut if cut > 0 else 900
            out.append((head, body[:cut].strip()))
            body = body[cut:].strip()
        if body:
            out.append((head, body))
    return out


def bm25_tokens(text: str):
    """非常轻量的中英混合 tokenizer: 英文/数字按词, 中文按字 + 相邻 bigram。"""
    t = text.lower()
    toks = re.findall(r"[a-z0-9]+", t)
    for seg in re.findall(r"[\u4e00-\u9fff]+", t):
        toks.extend(list(seg))
        toks.extend(seg[i:i + 2] for i in range(len(seg) - 1))
    return toks


class BM25Index:
    def __init__(self, texts, k1=1.5, b=0.75):
        self.k1 = k1
        self.b = b
        self.tf = [Counter(bm25_tokens(t)) for t in texts]
        self.dls = [sum(c.values()) for c in self.tf]
        self.N = len(texts)
        self.avgdl = (sum(self.dls) / self.N) if self.N else 0
        df = Counter()
        for c in self.tf:
            df.update(c.keys())
        self.df = df

    def scores(self, query: str):
        qterms = set(bm25_tokens(query))
        out = [0.0] * self.N
        if not qterms:
            return out
        for i, c in enumerate(self.tf):
            dl = self.dls[i] or 1
            s = 0.0
            for t in qterms:
                f = c.get(t)
                if not f:
                    continue
                df = self.df.get(t, 0)
                idf = math.log(1 + (self.N - df + 0.5) / (df + 0.5))
                s += idf * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / self.avgdl))
            out[i] = s
        return out


def rrf_scores(a, b, k=60, wa=1.0, wb=1.0):
    """Reciprocal Rank Fusion: 两路分各自排名, 名次倒数相加。
    实测(46条评测) w_a(dense)=0.2 · w_b(bm25)=1.0 最好(见 系统/评测/报告)。"""
    out = [0.0] * len(a)
    for sc, w in ((a, wa), (b, wb)):
        order = sorted(range(len(sc)), key=lambda i: -sc[i])
        for rank, i in enumerate(order, 1):
            out[i] += w / (k + rank)
    return out


def build_index(full: bool = False):
    """增量索引: 按 chunk 内容 hash 复用旧向量, 只 embed 新块。"""
    import hashlib
    t0 = time.time()

    files = scan_files()
    entries = []
    for p in files:
        try:
            text = p.read_text(encoding="utf-8")
        except Exception as e:                      # noqa: BLE001
            print(f"  ⚠ 跳过 {p}: {e}", file=sys.stderr)
            continue
        rel = str(p.relative_to(VAULT))
        for i, (head, body) in enumerate(chunk_text(text)):
            entries.append({"file": rel, "heading": head, "ord": i, "text": body,
                            "hash": hashlib.sha1(body.encode("utf-8")).hexdigest()})

    old = {}
    if DB.exists() and not full:
        try:
            con0 = sqlite3.connect(DB)
            cols = [c[1] for c in con0.execute("PRAGMA table_info(chunks)").fetchall()]
            if "hash" in cols:
                for h, v in con0.execute("SELECT hash, vec FROM chunks").fetchall():
                    old[h] = v
            else:
                print("→ 旧索引无 hash 列: 首次全量重建(之后就会增量)", file=sys.stderr)
            con0.close()
        except Exception as e:                      # noqa: BLE001
            print("  ⚠ 读旧索引失败,全量重建:", e, file=sys.stderr)

    missing = [e for e in entries if e["hash"] not in old]
    reembed = full or not old
    if reembed:
        missing = entries
        old = {}
    newvec = {}
    if missing:
        from fastembed import TextEmbedding  # noqa: PLC0415
        cache = VAULT / ".hfcache"
        cache.mkdir(exist_ok=True)
        print(f"→ 加载模型 {MODEL} · 新嵌入 {len(missing)} 块(复用 {len(entries)-len(missing)})…",
              file=sys.stderr)
        model = TextEmbedding(MODEL, cache_dir=str(cache))
        for e, v in zip(missing, model.embed([e["text"] for e in missing])):
            newvec[e["hash"]] = v.astype("float32").tobytes()
    else:
        print(f"→ 无变化: {len(entries)} 块都在索引里, 不需要重新嵌入")

    tmp = DB.with_suffix(".db.tmp")
    if tmp.exists():
        tmp.unlink()
    con = sqlite3.connect(tmp)
    con.execute("CREATE TABLE chunks (file TEXT, heading TEXT, ord INTEGER, text TEXT, hash TEXT, vec BLOB)")
    con.execute("CREATE INDEX idx_chunks_hash ON chunks(hash)")
    for e in entries:
        v = old.get(e["hash"]) or newvec.get(e["hash"])
        con.execute("INSERT INTO chunks VALUES (?,?,?,?,?,?)",
                    (e["file"], e["heading"], e["ord"], e["text"], e["hash"], v))
    mtime = max((p.stat().st_mtime for p in files), default=0)
    con.execute("CREATE TABLE meta (k TEXT, v TEXT)")
    con.execute("INSERT INTO meta VALUES ('built_at', ?)", (str(time.time()),))
    con.execute("INSERT INTO meta VALUES ('latest_mtime', ?)", (str(mtime),))
    con.commit(); con.close()
    os.replace(tmp, DB)
    print(f"✓ 索引完成: {len(files)} 个文件, {len(entries)} 个块 "
          f"(新嵌入 {len(newvec)} · 复用 {len(entries)-len(newvec)}), 耗时 {time.time()-t0:.1f}s → {DB.name}")


def check_stale(con) -> bool:
    row = con.execute("SELECT v FROM meta WHERE k='latest_mtime'").fetchone()
    if not row:
        return True
    files = scan_files()
    latest = max((p.stat().st_mtime for p in files), default=0)
    return latest > float(row[0]) + 1


def search(query: str, k: int, with_rg: bool, mode: str = "hybrid"):
    from fastembed import TextEmbedding  # noqa: PLC0415
    if not DB.exists():
        print("✗ 索引不存在,先运行: .venv/bin/python 系统/tools/search.py --index", file=sys.stderr)
        return 1
    con = sqlite3.connect(DB)
    if check_stale(con):
        print("⚠ 索引过期(有文件比索引新),结果可能不全。建议: --index 重建", file=sys.stderr)
    model = TextEmbedding(MODEL, cache_dir=str(VAULT / ".hfcache"))
    qvec = next(iter(model.query_embed([query]))).astype("float32")
    rows = con.execute("SELECT file, heading, text, vec FROM chunks").fetchall()
    import numpy as np
    dense = []
    for f, h, t, blob in rows:
        v = np.frombuffer(blob, dtype="float32")
        denom = (np.linalg.norm(v) * np.linalg.norm(qvec)) or 1e-9
        dense.append(float(np.dot(v, qvec) / denom))
    if mode == "dense":
        sims = dense
    else:
        bm = BM25Index([r[2] for r in rows])
        bs = bm.scores(query)
        sims = bs if mode == "bm25" else rrf_scores(dense, bs, wa=0.2)
    scored = [(float(sims[i]), rows[i][0], rows[i][1], rows[i][2]) for i in range(len(rows))]
    scored.sort(reverse=True)
    print(f"\n=== 语义命中 Top{k}(查询: {query})===")
    for rank, (s, f, h, t) in enumerate(scored[:k], 1):
        snippet = t.replace("\n", " ")[:180]
        print(f"{rank}. [{s:.3f}] {f} §{h}\n   {snippet}…")
    if mode == "dense" and (not scored or scored[0][0] < 0.45):
        print("⚠ 最高相关度偏低。按工作流:换 2-3 组同义词重试(中英文对照),仍无则如实说『库里没有』")
    if with_rg:
        import subprocess
        print("\n=== rg 关键词补充命中 ===")
        r = subprocess.run(["rg", "-i", "-m", "5", query, str(VAULT / "20知识库")],
                           capture_output=True, text=True)
        print(r.stdout.strip() or "(无精确命中)")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query", nargs="?")
    ap.add_argument("-k", type=int, default=5)
    ap.add_argument("--index", action="store_true", help="增量重建索引")
    ap.add_argument("--full", action="store_true", help="强制全量重建(忽略旧向量)")
    ap.add_argument("-r", "--rg", action="store_true")
    ap.add_argument("--mode", choices=["dense", "bm25", "hybrid"], default="hybrid")
    a = ap.parse_args()
    if a.index or a.full:
        build_index(full=a.full)
    elif a.query:
        sys.exit(search(a.query, a.k, a.rg, a.mode))
    else:
        ap.error("需要 <query> 或 --index")


if __name__ == "__main__":
    main()
