#!/usr/bin/env python3
"""politeness.py — mynote 全库共享的抓取限速器(默认同域名 30s 一次)

状态文件: <vault>/.rate_limit.json  {"hosts": {"example.com": <unix ts>}}
间隔配置: _系统/_发现源.json 的 "rate_limit_seconds"(默认 30)

用法:
    from politeness import wait_for_slot
    wait_for_slot(url)      # 需要等就等;随后记录该域名的本次请求时间
"""
import json
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

# 本文件位于 mynote/_系统/tools/,向上找含 20_知识库 的目录即 vault 根
VAULT = next(p for p in Path(__file__).resolve().parents if (p / "20_知识库").is_dir())
STATE = VAULT / "_系统" / ".rate_limit.json"
CONFIG = VAULT / "_系统" / "_发现源.json"


def interval_seconds() -> int:
    try:
        n = int(json.loads(CONFIG.read_text(encoding="utf-8")).get("rate_limit_seconds", 30))
        return max(0, n)
    except Exception:  # noqa: BLE001
        return 30


def _load() -> dict:
    try:
        d = json.loads(STATE.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except Exception:  # noqa: BLE001
        return {}


def _save(d: dict) -> None:
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(STATE)


def wait_for_slot(url: str, interval: int | None = None) -> None:
    """同一域名距上次请求不足 interval 秒就 sleep 到点。"""
    host = (urlparse(url).netloc or "").lower()
    if not host:
        return
    iv = interval_seconds() if interval is None else int(interval)
    if iv <= 0:
        return
    state = _load()
    hosts = state.setdefault("hosts", {})
    last = float(hosts.get(host, 0) or 0)
    wait = last + iv - time.time()
    if wait > 0:
        print(f"⏳ 限速: {host} 还需等待 {wait:.0f}s（{iv}s/次）", file=sys.stderr)
        time.sleep(wait)
    hosts[host] = time.time()
    _save(state)
