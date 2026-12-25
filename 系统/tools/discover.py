#!/usr/bin/env python3
"""discover.py —— mynote「定时发现」: 多源检索 → 去重 → 候选清单(手动版)

用法:
    .venv/bin/python 系统/tools/discover.py                 # 全部源,按 系统/发现源.json 配置跑
    .venv/bin/python 系统/tools/discover.py --days 7 --limit 20
    .venv/bin/python 系统/tools/discover.py --only arxiv,hn,rss
    .venv/bin/python 系统/tools/discover.py --no-write      # 只打印,不写报告/不记已见

设计:
    - 读 系统/发现源.json: 中英文关键词、RSS 订阅源
    - 源: arXiv API / Hacker News(Algolia) / GitHub Search / HF Daily Papers(hf-mirror) /
          RSS 订阅 / Bing 网页搜索(中英查询;本机实测覆盖差,尽力而为)
    - 跳过: 素材库.md 里已有的 URL + 系统/发现/seen.json 已见过的 URL
    - 输出: 控制台摘要 + 系统/发现/YYYY-MM-DD-HHMM发现.md 报告; 本轮已报告 URL 记入 seen
    - 只产候选,不改知识树、不入素材表。看中的链接用 `采集:<url>` 或 collect.py 走正常流程
"""
import argparse
import json
import re
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

import requests
from bs4 import BeautifulSoup

try:
    import feedparser
except ImportError:  # pragma: no cover
    feedparser = None

# 本文件位于 mynote/系统/tools/,向上找含 20知识库 的目录即 vault 根
VAULT = next(p for p in Path(__file__).resolve().parents if (p / "20知识库").is_dir())
_TOOLS = Path(__file__).resolve().parent
if str(_TOOLS) not in sys.path:
    sys.path.insert(0, str(_TOOLS))
from politeness import wait_for_slot  # noqa: E402  同域名 30s 限速

DISC = VAULT / "系统" / "发现"
CONFIG = VAULT / "系统" / "发现源.json"
SEEN_FILE = DISC / "seen.json"
STATS_FILE = VAULT / "系统" / "发现源统计.json"
HOST_STATS = {}

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")
HEADERS = {"User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"}

# 检索词相关性过滤(中英都要兼容)
RELEVANT = re.compile(
    r"(?i)((?<![a-z0-9])llm(?![a-z0-9])|large language model|"
    r"(?<![a-z0-9])agents?(?![a-z0-9])|agentic|(?<![a-z0-9])harness(?![a-z0-9])|"
    r"harness engineering|context engineering|coding agent|tool[- ]use|claude|chatgpt|"
    r"(?<![a-z0-9])gpt(?![a-z0-9])|openai|anthropic|deepseek|gemini|llama|"
    r"(?<![a-z0-9])mcp(?![a-z0-9])|大模型|智能体|上下文工程|提示词|agent\s*框架|智能体框架)"
)


def log(msg=""):
    print(msg, file=sys.stderr)


def norm_ws(s):
    return re.sub(r"\s+", " ", s or "").strip()


def canon(url):
    """URL 归一化,用于去重。"""
    u = (url or "").strip().strip("<>\"'")
    if not u:
        return ""
    if u.startswith("//"):
        u = "https:" + u
    try:
        p = urlparse(u)
    except ValueError:
        return u
    host = p.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    path = p.path.rstrip("/") or "/"
    if host.endswith("arxiv.org") and path.startswith("/abs/"):
        path = re.sub(r"v\d+$", "", path)          # arXiv 版本号不算新文章
    q = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True)
         if not k.lower().startswith("utm_") and k.lower() not in ("ref", "source", "spm")]
    scheme = "https" if p.scheme in ("http", "https") else p.scheme
    return urlunparse((scheme, host, path, "", urlencode(q), ""))


def http_get(url, params=None, timeout=30, tries=3, headers=None):
    h = headers or HEADERS
    last = None
    for i in range(tries):
        try:
            wait_for_slot(url)                 # 同域名 30s 一次,防封 IP
            r = requests.get(url, params=params, headers=h, timeout=timeout)
            r.raise_for_status()
            rec = HOST_STATS.setdefault(urlparse(url).netloc.lower(), {"ok": 0, "fail": 0})
            rec["ok"] += 1
            return r
        except Exception as e:  # noqa: BLE001
            last = e
            if i < tries - 1:
                time.sleep(2 * (i + 1))
    log(f"    ! 失败: {url[:90]} ({type(last).__name__}: {str(last)[:100]})")
    rec = HOST_STATS.setdefault(urlparse(url).netloc.lower(), {"ok": 0, "fail": 0})
    rec["fail"] += 1
    return None


def mk(title, url, source, date, summary="", kind=""):
    return {"title": norm_ws(title), "url": url, "source": source,
            "date": date or "", "summary": norm_ws(summary)[:500], "kind": kind}


def _add(out, seen, c):
    k = canon(c["url"])
    if not k or k in seen:
        return False
    seen.add(k)
    out.append(c)
    return True


# ---------------------------------------------------------------- 各来源

def fetch_arxiv(queries, since, per=8):
    out, seen = [], set()
    for q in queries:
        r = http_get("https://export.arxiv.org/api/query", params={
            "search_query": f'abs:"{q}"',
            "sortBy": "submittedDate", "sortOrder": "descending", "max_results": 30},
            timeout=40)
        if r is None:
            continue
        try:
            feed = feedparser.parse(r.text)  # 用解码后的 text:部分源会让 feedparser 误判编码
        except Exception as e:  # noqa: BLE001
            log("    ! arXiv 解析失败:", e)
            continue
        got = 0
        for e in feed.entries:
            date = (e.get("published") or e.get("updated") or "")[:10]
            if date and date < since:
                continue
            link = e.get("link") or ""
            title = e.get("title") or ""
            if not link or not title or not RELEVANT.search(title + " " + (e.get("summary") or "")):
                continue
            if _add(out, seen, mk(title, link, "arXiv", date, e.get("summary") or "", "arxiv")):
                got += 1
            if got >= per:
                break
        log(f"  arXiv · {q} → {got}")
        time.sleep(3)                                # arXiv API 礼貌间隔
    return out


def fetch_hn(queries, since, per=6):
    out, seen = [], set()
    since_ts = int(datetime.fromisoformat(since).timestamp())
    for q in queries:
        r = http_get("https://hn.algolia.com/api/v1/search_by_date",
                     params={"query": q, "tags": "story", "hitsPerPage": 50}, timeout=30)
        if r is None:
            continue
        got = 0
        for h in r.json().get("hits", []):
            if (h.get("created_at_i") or 0) < since_ts:
                continue
            title = h.get("title") or ""
            if not RELEVANT.search(title):
                continue
            date = datetime.fromtimestamp(h.get("created_at_i", 0)).strftime("%Y-%m-%d")
            url = h.get("url") or f"https://news.ycombinator.com/item?id={h.get('objectID')}"
            summ = f"HN {h.get('points', 0)} 分 · {h.get('num_comments', 0)} 评论"
            if _add(out, seen, mk(title, url, "Hacker News", date, summ, "hn")):
                got += 1
            if got >= per:
                break
        log(f"  HN · {q} → {got}")
    return out


def fetch_github(queries, since, per=5):
    out, seen = [], set()
    for q in queries:
        r = http_get("https://api.github.com/search/repositories", params={
            "q": f'"{q}" in:name,description created:>={since}', "sort": "stars", "order": "desc",
            "per_page": per},
            headers={**HEADERS, "Accept": "application/vnd.github+json"}, timeout=30)
        if r is None:
            continue
        got = 0
        for it in r.json().get("items", []):
            date = (it.get("created_at") or "")[:10]
            if date < since:
                continue
            desc = it.get("description") or ""
            title = f"{it.get('full_name', '')} — {desc[:80]}".strip(" —")
            summ = f"★{it.get('stargazers_count', 0)} · {it.get('language') or '?'} · {desc}"
            if _add(out, seen, mk(title, it.get("html_url") or "", "GitHub",
                                  date, summ, "github")):
                got += 1
        log(f"  GitHub · {q} → {got}")
        time.sleep(2)
    return out


def fetch_hf_papers(since, per=8):
    out, seen = [], set()
    r = http_get("https://hf-mirror.com/api/daily_papers", params={"limit": 100}, timeout=40)
    if r is None:
        return out
    try:
        data = r.json()
    except Exception:  # noqa: BLE001
        log("    ! HF papers 返回非 JSON")
        return out
    for it in data if isinstance(data, list) else []:
        p = it.get("paper") or {}
        title = it.get("title") or p.get("title") or ""
        summ = it.get("summary") or p.get("summary") or ""
        if not title or not RELEVANT.search(title):
            continue
        date = (it.get("publishedAt") or p.get("publishedAt") or "")[:10]
        if date and date < since:
            continue
        url = f"https://arxiv.org/abs/{p.get('id')}" if p.get("id") else (it.get("url") or "")
        if not url:
            continue
        if _add(out, seen, mk(title, url, "HF Daily Papers", date, summ, "hf")):
            if len(out) >= per:
                break
    log(f"  HF Daily Papers → {len(out)}")
    return out


def _feed_date(e):
    for k in ("published_parsed", "updated_parsed"):
        t = e.get(k)
        if t:
            try:
                return datetime(*t[:6]).strftime("%Y-%m-%d")
            except Exception:  # noqa: BLE001
                pass
    for k in ("published", "updated"):
        v = e.get(k) or ""
        if re.match(r"\d{4}-\d{2}-\d{2}", v):
            return v[:10]
    return ""


def fetch_rss(feeds, since, per_feed=10):
    out, seen = [], set()
    for f in feeds:
        r = http_get(f["url"], timeout=60)
        if r is None:
            continue
        try:
            feed = feedparser.parse(r.text)  # 用解码后的 text:部分源会让 feedparser 误判编码
        except Exception as e:  # noqa: BLE001
            log("    ! feed 解析失败:", f.get("name"), e)
            continue
        got = 0
        for e in feed.entries[:80]:
            title = e.get("title") or ""
            summ = e.get("summary") or e.get("description") or ""
            if not title or not RELEVANT.search(title):
                continue
            date = _feed_date(e)
            if date and date < since:
                continue
            link = e.get("link") or ""
            if not link:
                continue
            if _add(out, seen, mk(title, link, f.get("name", "RSS"), date, summ, "rss")):
                got += 1
            if got >= per_feed:
                break
        log(f"  RSS · {f.get('name')} → {got}")
    return out


_BING_DATE_EN = re.compile(r"^\s*([A-Z][a-z]{2} \d{1,2}, \d{4})")
_BING_DATE_ZH = re.compile(r"^\s*(\d{4})年(\d{1,2})月(\d{1,2})日")


def _bing_date(text):
    m = _BING_DATE_EN.match(text or "")
    if m:
        try:
            return datetime.strptime(m.group(1), "%b %d, %Y").strftime("%Y-%m-%d")
        except ValueError:
            pass
    m = _BING_DATE_ZH.match(text or "")
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    return ""


def _query_terms(q):
    return [t for t in re.split(r"\s+", q.lower().strip()) if t]


def fetch_bing(queries, since, per=4):
    """Bing 网页搜索(本机中文/英文结果质量都一般,只作兜底)。"""
    out, seen = [], set()
    for q in queries:
        r = http_get("https://cn.bing.com/search",
                     params={"q": q, "count": 20}, timeout=25)
        if r is None:
            continue
        soup = BeautifulSoup(r.text, "lxml")
        got = 0
        terms = _query_terms(q)
        for li in soup.select("li.b_algo"):
            a = li.select_one("h2 a")
            if a is None:
                continue
            url = a.get("href") or ""
            title = a.get_text(" ", strip=True)
            p = li.select_one(".b_caption p") or li.select_one("p")
            snippet = p.get_text(" ", strip=True) if p else ""
            if not url.startswith("http") or not title:
                continue
            if not RELEVANT.search(title + " " + snippet):
                continue
            # 多词查询:标题/摘要里至少要命中 2 个词,避免词典、泛化结果
            text = (title + " " + snippet).lower()
            if len(terms) >= 2:
                hits = sum(1 for t in terms if t in text)
                if hits < 2:
                    continue
            date = _bing_date(snippet)
            if not date or date < since:
                continue
            if _add(out, seen, mk(title, url, "Bing", date, snippet, "bing")):
                got += 1
            if got >= per:
                break
        log(f"  Bing · {q} → {got}")
        time.sleep(1.5)
    return out


# ---------------------------------------------------------------- 去重/报告

def load_known():
    known = set()
    for f in (VAULT / "20知识库").rglob("素材库.md"):
        try:
            for u in re.findall(r"https?://[^\s<>\"')）】\]]+", f.read_text(encoding="utf-8")):
                known.add(canon(u))
        except OSError:
            pass
    if SEEN_FILE.exists():
        try:
            known |= {canon(u) for u in json.loads(SEEN_FILE.read_text(encoding="utf-8"))}
        except Exception:  # noqa: BLE001
            pass
    for m in (VAULT / "原始素材").glob("*/meta.json"):
        try:
            known.add(canon(json.loads(m.read_text(encoding="utf-8")).get("url", "")))
        except Exception:  # noqa: BLE001
            pass
    return known


def _md_title(t):
    return (t or "").replace("[", "(").replace("]", ")").replace("|", "¦")


def write_report(cands, since, cfg, args):
    DISC.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d-%H%M")
    lines = [f"# 发现候选 · {datetime.now():%Y-%m-%d}", "",
             f"> 时间窗: {since} → {datetime.now():%Y-%m-%d}(近 {args.days} 天)  ",
             f"> 关键词 EN: {' / '.join(cfg['queries'].get('en', []))}  ",
             f"> 关键词 ZH: {' / '.join(cfg['queries'].get('zh', []))}  ",
             "> 本报告只是**候选**,尚未入素材表。看中后用 `采集:<url>` 或 collect.py 走正常流程(会查重、抓原文、入表待阅)。",
             "", f"共 {len(cands)} 条。", ""]
    by_src = {}
    for c in cands:
        by_src.setdefault(c["source"], []).append(c)
    for src, items in by_src.items():
        lines.append(f"## {src}({len(items)})")
        lines.append("")
        for i, c in enumerate(items, 1):
            lines.append(f"{i}. [{_md_title(c['title'])}]({c['url']}) — {c['date']}  ")
            if c.get("summary"):
                s = c["summary"].replace("\n", " ")[:220]
                lines.append(f"   > {s}")
        lines.append("")
    path = DISC / f"{stamp}发现.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def write_source_stats(cands):
    """记录来源健康: 每源本轮候选数 + 每 host 的 http ok/fail(累计)。"""
    from collections import Counter
    try:
        data = json.loads(STATS_FILE.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        data = {}
    now = datetime.now().isoformat(timespec="seconds")
    data["updated"] = now
    data["runs"] = int(data.get("runs", 0)) + 1
    cnt = Counter(c["source"] for c in cands)
    data["last_source_counts"] = dict(cnt)
    src = data.setdefault("sources", {})
    for name, n in cnt.items():
        rec = src.setdefault(name, {"runs": 0, "total": 0})
        rec["runs"] = rec.get("runs", 0) + 1
        rec["total"] = rec.get("total", 0) + n
        rec["last"] = n
        rec["last_date"] = now[:10]
    hosts = data.setdefault("hosts", {})
    for host, rec in HOST_STATS.items():
        h = hosts.setdefault(host, {"ok": 0, "fail": 0})
        h["ok"] = h.get("ok", 0) + rec.get("ok", 0)
        h["fail"] = h.get("fail", 0) + rec.get("fail", 0)
        h["last_run"] = now
    STATS_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return data


def pick_rss_balanced(items, total=10):
    """RSS 组内按源轮转: 每源先取最新 1 条, 再各取第 2 条(每源最多 2, 总共 total)。
    源顺序按各自最新日期倒序, 且按日期轮换起点 —— 避免大 feed 按日期把新源全挤掉。"""
    from collections import defaultdict
    by = defaultdict(list)
    for c in items:
        by[c.get("source", "RSS")].append(c)
    for v in by.values():
        v.sort(key=lambda c: c["date"] or "", reverse=True)
    srcs = sorted(by, key=lambda s: by[s][0]["date"] or "", reverse=True)
    if srcs:
        shift = datetime.now().toordinal() % len(srcs)
        srcs = srcs[shift:] + srcs[:shift]
    out = []
    for round_i in range(2):
        for s in srcs:
            if len(out) >= total:
                return out
            if len(by[s]) > round_i:
                out.append(by[s][round_i])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=None)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--only", default="",
                    help="逗号分隔: arxiv,hn,github,hf,rss,bing")
    ap.add_argument("--no-write", action="store_true")
    args = ap.parse_args()

    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    days = args.days or cfg.get("lookback_days", 14)
    limit = args.limit or cfg.get("limit", 30)
    args.days = days
    since = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    q_en = cfg["queries"].get("en", [])
    q_zh = cfg["queries"].get("zh", [])
    all_q = q_en + q_zh
    only = {x.strip() for x in args.only.split(",") if x.strip()} or None

    log(f"→ 发现扫描 · 时间窗 {since} 起 · 关键词 {len(all_q)} 个(中英)")
    cands = []
    if not only or "arxiv" in only:
        cands += fetch_arxiv(all_q, since)
    if not only or "hn" in only:
        cands += fetch_hn(all_q, since)
    if not only or "github" in only:
        cands += fetch_github(q_en, since)
    if not only or "hf" in only:
        cands += fetch_hf_papers(since)
    if not only or "rss" in only:
        cands += fetch_rss(cfg.get("rss_feeds", []), since)
    if not only or "bing" in only:
        bq = all_q + cfg.get("wechat_queries", [])
        cands += fetch_bing(bq, since)

    known = load_known()
    fresh = []
    seen = set()
    for c in cands:
        k = canon(c["url"])
        if not k or k in known or k in seen:
            continue
        seen.add(k)
        fresh.append(c)

    # 按来源配额均衡选取:避免某天 HN 刷屏把 arXiv/论文/公众号全挤掉
    from collections import defaultdict
    source_caps = {"arxiv": 8, "hn": 5, "github": 5, "hf": 5, "bing": 3, "rss": 15}
    groups = defaultdict(list)
    for c in fresh:
        groups[c.get("kind", "")].append(c)
    selected = []
    for kind, items in groups.items():
        if kind == "rss":
            selected += pick_rss_balanced(items, source_caps.get("rss", 10))
            continue
        items.sort(key=lambda c: c["date"] or "", reverse=True)
        selected += items[:source_caps.get(kind, 5)]
    selected.sort(key=lambda c: c["date"] or "", reverse=True)
    picked = selected[:limit]

    print(f"\n=== 发现候选 · {datetime.now():%Y-%m-%d} · 近 {days} 天 ===")
    print(f"共抓到 {len(cands)} 条 → 去重/剔除已知后 {len(fresh)} 条 → 取 {len(picked)} 条\n")
    for i, c in enumerate(picked, 1):
        print(f"[{i:02d}] {c['date']}  {c['source']:<16} {c['title'][:90]}")
        print(f"     {c['url']}")
    from collections import Counter
    if picked:
        print("\n来源分布:", dict(Counter(c["source"] for c in picked)))

    if args.no_write:
        print("\n(--no-write: 未写报告,未记 seen)")
        return

    path = write_report(picked, since, cfg, args)
    DISC.mkdir(exist_ok=True)
    try:
        old = json.loads(SEEN_FILE.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        old = {}
    today = datetime.now().strftime("%Y-%m-%d")
    for c in picked:
        old.setdefault(canon(c["url"]), today)
    SEEN_FILE.write_text(json.dumps(old, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n报告: {path}")
    print(f"已记 seen: {len(picked)} 条 → {SEEN_FILE.name}")
    st = write_source_stats(cands)
    hb = st.get("hosts", {})
    print(f"来源健康: {len(hb)} 个 host · 本轮 ok {sum(v.get('ok',0) for v in HOST_STATS.values())} / fail {sum(v.get('fail',0) for v in HOST_STATS.values())} → 系统/发现源统计.json")


if __name__ == "__main__":
    main()
