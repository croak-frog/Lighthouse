#!/usr/bin/env python3
"""bookupdater.py — 每天 04:00 检查三本书(书稿)是否更新

用法:
    .venv/bin/python 系统/tools/bookupdater.py            # 查 + 有更新就同步
    .venv/bin/python 系统/tools/bookupdater.py --check     # 只查, 不动文件
    .venv/bin/python 系统/tools/bookupdater.py --dry-run   # 只打印计划

做法:
  1. remote HEAD: git ls-remote(wayland/harness) / GitHub API(claude-code-cookbook)
  2. 和 系统/书稿状态.json 的 sha 比
  3. 变了 → 下 codeload zip → 先清目标 原始素材/<书>/ 再按原规则(sync subset)同步 → 重生成 source.md + meta
  4. 打印 added / changed / removed 文件清单（供 agent 决定是否补写知识篇）
  5. 更新 state 的 sha/checked
"""
import argparse
import hashlib
import io
import json
import shutil
import subprocess
import sys
import time
import zipfile
from datetime import date
from pathlib import Path

import requests

VAULT = next(p for p in Path(__file__).resolve().parents if (p / "20知识库").is_dir())
STATE = VAULT / "系统" / "书稿状态.json"
H = {"Accept": "application/vnd.github+json", "User-Agent": "mynote-bookupdater"}

BOOKS = {
    "ai-agent-book": {"repo": "Kocoro-lab/ai-agent-book", "branch": "main",
                      "dest": "原始素材/20261225AI-Agent架构全书", "kind": "wayland"},
    "claude-code-cookbook": {"repo": "zhu1090093659/claude-code-cookbook", "branch": "main",
                              "dest": "原始素材/20261225Claude-Code源码教学指南", "kind": "ccbook"},
    "harness-engineering": {"repo": "deusyu/harness-engineering", "branch": "main",
                             "dest": "原始素材/20261225Harness-Engineering学习档案", "kind": "harness"},
}


def load_state():
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return {"books": {}}


def save_state(st):
    STATE.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")


def remote_sha(book):
    repo, br = book["repo"], book.get("branch", "main")
    try:
        r = subprocess.run(["git", "ls-remote", f"https://github.com/{repo}.git", "HEAD"],
                           capture_output=True, text=True, timeout=40,
                           env={"GIT_TERMINAL_PROMPT": "0", "PATH": "/usr/bin:/bin:/usr/sbin:/sbin"})
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.split()[0], "ls-remote"
    except Exception:  # noqa: BLE001
        pass
    try:
        r = requests.get(f"https://api.github.com/repos/{repo}/commits/{br}", headers=H, timeout=30)
        if r.status_code == 200:
            return r.json()["sha"], "api"
        print(f"    API {r.status_code}: {r.text[:100]}")
    except Exception as e:  # noqa: BLE001
        print(f"    remote_sha err: {type(e).__name__}: {str(e)[:80]}")
    return None, None


def digest(dest):
    if not dest.exists():
        return {}
    out = {}
    for p in dest.rglob("*.md"):
        rel = str(p.relative_to(dest))
        if rel == "source.md":
            continue
        out[rel] = hashlib.sha1(p.read_bytes()).hexdigest()
    return out


def files_from_zip(kind, z):
    names = [n for n in z.namelist() if not n.endswith("/")]
    root = names[0].split("/")[0] + "/"
    out = {}
    for n in names:
        if not n.endswith(".md"):
            continue
        rel = n[len(root):]
        if kind == "wayland":
            if not rel.startswith("zh/"):
                continue
            r2 = rel[len("zh/"):]
            if r2 == "TABLE_OF_CONTENTS.md":
                continue
            out[r2] = z.read(n)
        elif kind == "ccbook":
            if rel.startswith("books/") and "/第" in rel:
                out[rel.split("/")[-1]] = z.read(n)
        else:
            out[rel] = z.read(n)
    return out


def rebuild_source(dest):
    meta = json.loads((dest / "meta.json").read_text(encoding="utf-8"))
    parts = []
    for p in sorted(dest.rglob("*.md")):
        rel = p.relative_to(dest).as_posix()
        if rel == "source.md":
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        parts.append(f"\n\n<!-- file: {rel} -->\n\n" + txt)
    title = meta.get("title", dest.name)
    combined = (f"---\ntitle: {title}（书稿全文）\nsource: {meta.get('url', '')}\n"
                f"author: {meta.get('author', '')}\nlicense: {meta.get('license', '')}\n"
                f"repo: {meta.get('repo', '')}\ncoverage: 全文\n---\n\n"
                f"# {title}\n\n> 本文件由书稿原文合并,供检索用;分章阅读见同目录。\n" + "".join(parts))
    (dest / "source.md").write_text(combined, encoding="utf-8")
    meta["chars"] = len(combined)
    meta["coverage"] = "全文"
    (dest / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")


def sync_one(key, book):
    repo = book["repo"]
    r = requests.get(f"https://codeload.github.com/{repo}/zip/refs/heads/{book['branch']}",
                     timeout=300)
    r.raise_for_status()
    z = zipfile.ZipFile(io.BytesIO(r.content))
    files = files_from_zip(book["kind"], z)
    dest = VAULT / book["dest"]
    old = digest(dest)
    newhash = {k: hashlib.sha1(v).hexdigest() for k, v in files.items()}
    added = sorted(set(newhash) - set(old))
    removed = sorted(set(old) - set(newhash))
    changed = sorted(k for k in set(old) & set(newhash) if old[k] != newhash[k])

    meta_raw = (dest / "meta.json").read_text(encoding="utf-8")
    shutil.rmtree(dest)
    dest.mkdir(parents=True, exist_ok=True)
    for rel, b in files.items():
        p = dest / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b)
    (dest / "meta.json").write_text(meta_raw, encoding="utf-8")
    rebuild_source(dest)
    return added, changed, removed, len(files)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="只查,不下载/不改")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    st = load_state()
    today = date.today().isoformat()
    print(f"→ 书稿更新检查 {today}")
    upd = []
    for key, book in BOOKS.items():
        sha, how = remote_sha(book)
        old = (st.get("books", {}).get(key) or {}).get("sha")
        print(f"  {key}: remote {str(sha)[:12] or '?'} ({how}) vs local {str(old)[:12] or '?'}")
        if sha and old and sha != old:
            upd.append(key)
        if sha and not old:
            st.setdefault("books", {}).setdefault(key, {})["sha"] = sha
            st["books"][key]["checked"] = today
            if not a.check:
                continue          # 初始化基线:不下载(本地副本即当前版本)
        if a.check or not sha:
            continue
        if old and sha == old:
            st["books"][key]["checked"] = today
            continue
        # changed → sync
        if a.dry_run:
            print(f"    would update {key}")
            continue
        try:
            added, changed, removed, n = sync_one(key, book)
            st["books"][key]["sha"] = sha
            st["books"][key]["checked"] = today
            print(f"    ✓ synced {key}: {n} files · +{len(added)} ~{len(changed)} -{len(removed)}")
            for lab, arr in (("+", added), ("~", changed), ("-", removed)):
                for f in arr[:30]:
                    print(f"      {lab} {f}")
            if len(arr) > 30:
                print(f"      ... and {len(arr)-30} more")
        except Exception as e:  # noqa: BLE001
            print(f"    ✗ sync failed {key}: {type(e).__name__}: {str(e)[:200]}")

    if not a.check and not a.dry_run:
        st["checked"] = today
        save_state(st)
    print(f"→ 结果: {'需更新 ' + ','.join(upd) if upd else '没有更新'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
