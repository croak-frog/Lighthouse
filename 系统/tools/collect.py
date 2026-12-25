#!/usr/bin/env python3
"""collect.py —— mynote 唯一采集入口(折中派架构)

用法:
    .venv/bin/python 系统/tools/collect.py "<url>" [--theme "<主题名>"] [--force]

流程:
    1. 浏览器 UA 抓取页面(30s 超时,重试 2 次)
    2. trafilatura 本地正文抽取;不可用或抽取失败时回退到正则兜底
       (微信公众号按 js_content / og:title / js_name 专门处理)
    3. 原文 + 元数据落盘 原始素材/<YYYYMMDD>_<短标题>_<来源>/
    4. 全库查重(扫所有 素材库.md 的同 URL)
    5. 打印九列表行(状态=待阅)与后续动作提示

退出码: 0 成功 | 2 抓取失败 | 3 重复 URL(用 --force 强采)
"""
import argparse
import html as htmllib
import json
import os
import re
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

# 本文件位于 mynote/系统/tools/,向上找含 20知识库 的目录即 vault 根
VAULT = next(p for p in Path(__file__).resolve().parents if (p / "20知识库").is_dir())
_DEPS = VAULT / ".deps"                                 # pip --target 自包含依赖目录
if _DEPS.is_dir() and str(_DEPS) not in sys.path:
    sys.path.insert(0, str(_DEPS))
_TOOLS = Path(__file__).resolve().parent
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))
from politeness import wait_for_slot  # noqa: E402  同域名 30s 限速

# crawl4ai / Playwright 的缓存与浏览器都放仓库内(不改用户主目录)
os.environ.setdefault("CRAWL4_AI_BASE_DIRECTORY", str(VAULT))
os.environ.setdefault("CRAWL4AI_NO_CLOUD_NOTICE", "1")
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", str(VAULT / ".playwright-browsers"))
RAW = VAULT / "原始素材"
KB = VAULT / "20知识库"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")

THEME_TABLE_HEADER = """# 素材库 · {theme}

> 九列规格 · 行保留不删 · 状态由用户裁决驱动 · 规格细则见 [[../../../系统/工作流|工作流.md]]
>
> 状态流转:`待阅` →(用户认可)→ `待入库` →(③入库后)→ `已入库` / 用户否决 → `不入库`

| 子主题 | 文章名(链接) | 来源 | 作者 | 发布时间 | 描述 | 推荐指数 | 状态 | 备注 |
|---|---|---|---|---|---|---|---|---|
"""


def log(msg: str) -> None:
    print(msg, file=sys.stderr)


def fetch(url: str, tries: int = 3) -> str:
    last_err = None
    for i in range(tries):
        try:
            wait_for_slot(url)
            req = urllib.request.Request(url, headers={
                "User-Agent": UA,
                "Accept": "text/html,application/xhtml+xml",
                "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            })
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw = resp.read()
                for enc in ("utf-8", "gb18030"):
                    try:
                        return raw.decode(enc)
                    except UnicodeDecodeError:
                        continue
                return raw.decode("utf-8", errors="ignore")
        except Exception as e:                      # noqa: BLE001
            last_err = e
            if i < tries - 1:
                time.sleep(2 * (i + 1))
    raise RuntimeError(f"抓取失败({last_err})") from last_err


def fetch_js(url: str) -> str:
    """crawl4ai(Playwright headless) 渲染 JS 页面, 返回 HTML; 失败返回空串。"""
    try:
        import asyncio
        from crawl4ai import AsyncWebCrawler  # noqa: PLC0415

        async def _run():
            async with AsyncWebCrawler(headless=True) as crawler:
                r = await crawler.arun(url=url)
                return r.html if getattr(r, "success", False) and r.html else ""

        return asyncio.run(_run())
    except Exception as e:  # noqa: BLE001
        log(f"    ! crawl4ai 失败: {type(e).__name__}: {str(e)[:120]}")
        return ""


def _strip_tags(fragment: str) -> str:
    frag = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", fragment, flags=re.S | re.I)
    frag = re.sub(r"<(p|section|div|h[1-6]|li|br|tr)[^>]*>", "\n", frag, flags=re.I)
    frag = re.sub(r"</(p|section|div|h[1-6]|li|tr)>", "\n", frag, flags=re.I)
    frag = re.sub(r"<td[^>]*>", " | ", frag, flags=re.I)
    frag = re.sub(r"<[^>]+>", "", frag)
    frag = htmllib.unescape(frag)
    lines = [l.strip() for l in frag.split("\n")]
    return "\n".join(l for l in lines if l)


def _meta(html: str, pattern: str) -> str:
    m = re.search(pattern, html, re.S | re.I)
    return htmllib.unescape(m.group(1)).strip() if m else ""


def _wechat_create_date(html: str) -> str:
    """微信公众号的发布时间:页面里的 create_time 是 Unix 时间戳。"""
    m = re.search(r'var create_time\s*=\s*"(\d+)"', html)
    if m:
        try:
            return datetime.fromtimestamp(int(m.group(1))).strftime("%Y-%m-%d")
        except (ValueError, OSError):
            pass
    return ""


def extract(html: str, url: str) -> dict:
    """返回 dict(title, author, date, text, extractor)。"""
    # —— trafilatura 优先 ——
    try:
        import trafilatura  # noqa: PLC0415
        extracted = trafilatura.bare_extraction(
            html, url=url, include_comments=False, include_tables=True,
            favor_recall=True, with_metadata=True)
        if extracted is not None and not isinstance(extracted, dict):
            # trafilatura >= 2.4 returns a Document object; older versions returned a dict
            extracted = extracted.as_dict()
        if extracted and (extracted.get("text") or "").strip():
            text = extracted["text"].strip()
            return {
                "title": (extracted.get("title") or "").strip() or _meta(html, r"<title[^>]*>(.*?)</title>"),
                "author": (extracted.get("author") or "").strip(),
                "date": _wechat_create_date(html) or (str(extracted.get("date") or "")).strip()[:10],
                "text": text,
                "extractor": f"trafilatura {trafilatura.__version__}",
            }
    except ImportError:
        pass
    except Exception as e:                          # noqa: BLE001
        log(f"⚠ trafilatura 抽取异常,回退正则: {e}")

    # —— 兜底:微信公众号专门处理 → 通用标签剥离 ——
    text = _meta(html, r'<div[^>]*id="js_content"[^>]*>(.*)?<div class="rich_media_tool') \
        or _meta(html, r"<article[^>]*>(.*?)</article>") or ""
    if not text:
        body = re.search(r"<body[^>]*>(.*)</body>", html, re.S | re.I)
        text = body.group(1) if body else html
    text = _strip_tags(text)
    title = _meta(html, r'<meta property="og:title" content="(.*?)"') \
        or _meta(html, r"<h1[^>]*>(.*?)</h1>") \
        or _meta(html, r"<title[^>]*>(.*?)</title>")
    author = _meta(html, r'<meta property="og:article:author" content="(.*?)"') \
        or _strip_tags(_meta(html, r'<span[^>]*class="[^"]*rich_media_meta_nickname[^"]*"[^>]*>(.*?)</span>'))
    date = _wechat_create_date(html) \
        or _meta(html, r'<meta property="article:published_time" content="(.*?)"')[:10]
    return {"title": title, "author": author, "date": date, "text": text,
            "extractor": "regex-fallback"}


def clean_cell(s: str) -> str:
    return re.sub(r"\s*\n\s*", " ", s.replace("|", "\\|")).strip()


def _slugify(text: str, limit: int = 30) -> str:
    s = re.sub(r"[^0-9A-Za-z\u4e00-\u9fff]+", "-", text or "").strip("-")
    return s[:limit].strip("-") or "untitled"


def dedup_check(url: str) -> str | None:
    for tbl in KB.glob("*/**/素材库.md"):
        if url in tbl.read_text(encoding="utf-8"):
            return str(tbl)
    return None


def ensure_theme(theme: str | None) -> Path | None:
    if not theme:
        return None
    for d in KB.iterdir():
        if d.is_dir() and (d / theme).is_dir():
            return d / theme
    if (KB / theme).is_dir():
        return KB / theme
    log(f"⚠ 主题「{theme}」不存在,已创建目录与素材表(记得在 00目录.md 登记)")
    d = KB / theme
    d.mkdir(parents=True, exist_ok=True)
    (d / "素材库.md").write_text(THEME_TABLE_HEADER.format(theme=theme), encoding="utf-8")
    return d


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--theme", help="素材归属主题(即 20知识库/<大类>/<主题> 的主题目录名)")
    ap.add_argument("--force", action="store_true", help="跳过查重")
    ap.add_argument("--js", action="store_true", help="强制用 crawl4ai JS 渲染")
    ap.add_argument("--nojs", action="store_true", help="关闭 crawl4ai JS fallback")
    args = ap.parse_args()

    dup = dedup_check(args.url)
    if dup and not args.force:
        log(f"✗ 该 URL 已存在于: {dup}\n  确认要重采请加 --force")
        return 3

    log("→ 抓取页面…")
    try:
        page = fetch(args.url)
    except RuntimeError as e:
        log(f"✗ {e}\n  建议:换源 / 稍后再试 / 以『仅索引层』入表并在备注标注")
        return 2
    log(f"  抓回 {len(page) // 1024} KB")

    info = extract(page, args.url)
    text_len = len(info["text"])
    if args.js or (text_len < 300 and not args.nojs):
        log("→ 正文偏短, 尝试 crawl4ai(Playwright) JS 渲染…")
        wait_for_slot(args.url)                 # 再次访问同域, 仍守 30s 限速
        jshtml = fetch_js(args.url)
        if jshtml:
            info2 = extract(jshtml, args.url)
            if args.js or len(info2["text"]) > text_len:
                info = info2
                info["extractor"] = f"{info2['extractor']}+crawl4ai"
                text_len = len(info["text"])
                page = jshtml
                log(f"   crawl4ai 后正文 {text_len} 字")
    coverage = "完整" if text_len >= 800 else ("较全" if text_len >= 300 else "仅索引层(正文未抓回)")
    log(f"→ 抽取完成: {info['extractor']},正文 {text_len} 字,覆盖度={coverage}")

    source = clean_cell(_meta(page, r'<meta property="og:site_name" content="(.*?)"')) or "待补"

    # 目录名: YYYYMMDD_短标题_来源 (同 URL 复用旧目录;重名加 -2/-3)
    existing = None
    for m in RAW.glob("*/meta.json"):
        try:
            if json.loads(m.read_text(encoding="utf-8")).get("url") == args.url:
                existing = m.parent
                break
        except Exception:  # noqa: BLE001
            pass
    if existing is not None:
        out_dir = existing
    else:
        base = RAW / f"{datetime.now():%Y%m%d}{_slugify(info['title'], 30)}{_slugify(source, 12)}"
        out_dir = base
        n = 2
        while out_dir.exists():
            out_dir = Path(str(base) + f"-{n}")
            n += 1
    out_dir.mkdir(parents=True, exist_ok=True)

    front = (f"---\ntitle: {info['title']}\nurl: {args.url}\n"
             f"author: {info['author'] or '未知'}\ndate_published: {info['date'] or '未知'}\n"
             f"fetched_at: {datetime.now():%Y-%m-%d %H:%M}\nextractor: {info['extractor']}\n"
             f"coverage: {coverage}\n---\n\n# {info['title']}\n\n{info['text']}\n")
    (out_dir / "source.md").write_text(front, encoding="utf-8")
    (out_dir / "meta.json").write_text(json.dumps(
        {"url": args.url, **{k: info[k] for k in ("title", "author", "date", "extractor")},
         "coverage": coverage, "chars": text_len,
         "fetched_at": datetime.now().isoformat(timespec="seconds")},
        ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"→ 已落盘: {out_dir}/source.md")

    today = f"{datetime.now():%Y-%m-%d}"
    desc = clean_cell(info["text"][:60]) or "(待补描述)"
    row = (f"| {clean_cell(args.theme or '')} | [{clean_cell(info['title'])}]({args.url}) | "
           f"{source} | "
           f"{clean_cell(info['author']) or '待补'} | {info['date'] or '未知'} | {desc}… | "
           f"★★★(待评) | 待阅 | 采集{today}·{info['extractor'].split()[0]}·{coverage} |")
    ensure_theme(args.theme)

    print("\n=== 九列表行(粘贴到对应主题 素材库.md)===")
    print(row)
    print("\n=== 后续(agent 执行)===")
    print("1. 复核描述与推荐指数(调星必附理由,写进备注)")
    print(f"2. 粘贴到: 20知识库/<大类>/{args.theme or '?'}/素材库.md,并在 00目录.md 更新条数")
    print("3. commit: 采集: " + clean_cell(info["title"])[:40])
    print("4. 用户裁决后再执行: 更新知识库:" + (args.theme or "?"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
