#!/usr/bin/env python3
"""add_source.py — 给 mynote 的「发现」添加信源

用法:
    .venv/bin/python _系统/tools/add_source.py <url> [--name "显示名"] [--rss]
    .venv/bin/python _系统/tools/add_source.py --list
    .venv/bin/python _系统/tools/add_source.py --remove "显示名"

自动流程:
    1. 请求该 URL(走 politeness 同域名 30s 限速)
    2. 如果它本身就是 RSS/Atom → 验证后加入 rss_feeds
    3. 如果是 HTML → 找 <link rel="alternate" type="application/rss+xml" href=...> → 跟随验证 → 加入
    4. 找不到 feed → 给出提示，不改配置
"""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

# 本文件位于 mynote/_系统/tools/,向上找含 20_知识库 的目录即 vault 根
VAULT = next(p for p in Path(__file__).resolve().parents if (p / "20_知识库").is_dir())
_TOOLS = Path(__file__).resolve().parent
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))
from politeness import wait_for_slot  # noqa: E402

CONFIG = VAULT / "_系统" / "_发现源.json"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")
HEADERS = {"User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"}


def load():
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def save(cfg):
    CONFIG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _looks_feed(resp):
    ct = (resp.headers.get("content-type") or "").lower()
    head = resp.content[:2000].lower()
    return ("xml" in ct or "rss" in ct or "atom" in ct
            or b"<rss" in head or b"<feed" in head)


def _validate_feed(content):
    """返回 (ok, entries, title)。"""
    try:
        import feedparser  # noqa: PLC0415
        d = feedparser.parse(content)
        n = len(getattr(d, "entries", []))
        title = (d.feed.get("title") if getattr(d, "feed", None) else "") or ""
        return n > 0, n, title
    except Exception:  # noqa: BLE001
        return False, 0, ""


def _add_rss(cfg, url, name):
    url = url.rstrip("/")
    for f in cfg.get("rss_feeds", []):
        if f.get("url", "").rstrip("/") == url:
            print(f"已存在: {f.get('name')}  {f.get('url')}")
            return False
        if name and f.get("name") == name:
            print(f"同 name 已存在: {name}  {f.get('url')}")
            return False
    cfg.setdefault("rss_feeds", []).append({"name": name, "url": url})
    save(cfg)
    print(f"✓ 已加入 RSS 源: {name}  {url}")
    return True


def cmd_add(url, name=None, force_rss=False):
    cfg = load()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    host = urlparse(url).netloc
    print(f"→ 请求 {url} …")
    wait_for_slot(url)
    try:
        r = requests.get(url, headers=HEADERS, timeout=30)
        r.raise_for_status()
    except Exception as e:  # noqa: BLE001
        print(f"✗ 请求失败: {type(e).__name__}: {str(e)[:150]}")
        return 1

    if force_rss or _looks_feed(r):
        ok, n, ftitle = _validate_feed(r.content)
        if not ok:
            print("✗ 内容看起来像 feed 但解析不到条目(可能被反爬/JS 拦截)")
            return 1
        nm = name or ftitle or host
        print(f"  发现 RSS: entries={n}, title={ftitle!r}")
        _add_rss(cfg, url, nm)
        return 0

    # HTML: 找 <link rel="alternate" type="application/rss+xml"...>
    soup = BeautifulSoup(r.text, "lxml")
    link = None
    for l in soup.find_all("link", href=True):
        t = (l.get("type") or "").lower()
        if "rss" in t or "atom" in t:
            link = l
            break
    if link is None:
        # 退一步: 页面文本里出现 feed 线索
        print("✗ 该页面没有声明 RSS/Atom feed（<link rel=alternate ...>）")
        print("  → 可把 feed 地址直接给我；或以后用 site: 方式（待接入）。")
        return 1

    feed_url = urljoin(url, link["href"])
    print(f"  页面声明了 feed: {feed_url}  (即将再等限速)")
    wait_for_slot(feed_url)
    try:
        r2 = requests.get(feed_url, headers=HEADERS, timeout=30)
        r2.raise_for_status()
    except Exception as e:  # noqa: BLE001
        print(f"✗ feed 请求失败: {type(e).__name__}: {str(e)[:150]}")
        return 1
    ok, n, ftitle = _validate_feed(r2.content)
    if not ok:
        print("✗ 页面声明的 feed 解析不到条目")
        return 1
    nm = name or (link.get("title") or ftitle or host).strip()
    print(f"  发现 RSS: entries={n}, title={ftitle!r}")
    _add_rss(cfg, feed_url, nm)
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url", nargs="?")
    ap.add_argument("--name")
    ap.add_argument("--rss", action="store_true", help="强制把该 URL 当作 RSS")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--remove", metavar="NAME")
    a = ap.parse_args()

    cfg = load()
    if a.list:
        print(f"RSS 源 {len(cfg.get('rss_feeds', []))} 个:")
        for f in cfg.get("rss_feeds", []):
            print(f"  - {f.get('name')}: {f.get('url')}")
        return 0
    if a.remove:
        before = len(cfg.get("rss_feeds", []))
        cfg["rss_feeds"] = [f for f in cfg.get("rss_feeds", [])
                            if f.get("name") != a.remove and f.get("url") != a.remove]
        if len(cfg["rss_feeds"]) == before:
            print(f"没找到: {a.remove}")
            return 1
        save(cfg)
        print(f"已删除: {a.remove}")
        return 0
    if not a.url:
        ap.error("需要 <url> 或 --list/--remove")
    return cmd_add(a.url, a.name, a.rss)


if __name__ == "__main__":
    sys.exit(main())
