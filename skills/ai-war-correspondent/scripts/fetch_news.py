#!/usr/bin/env python3
"""Fetch AI news candidates from official blogs, reputable press, and arXiv."""

from __future__ import annotations

import argparse
import gzip
import json
import re
import ssl
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from pathlib import Path
from urllib.parse import urlparse, urlunparse
from zoneinfo import ZoneInfo

USER_AGENT = "chen-ai-skill-ai-war-correspondent/1.0"
TIMEOUT = 20

AI_HINTS = re.compile(
    r"\b(ai|a\.i\.|llm|gpt|chatgpt|openai|claude|anthropic|gemini|deepmind|"
    r"gemma|grok|xai|llama|meta ai|qwen|deepseek|mistral|copilot|sora|"
    r"generative|foundation model|machine learning|neural)\b|"
    r"大模型|人工智能|生成式",
    re.I,
)

VENDOR_PATTERNS = [
    ("OpenAI / GPT", re.compile(r"openai|chatgpt|\bgpt-?\d|\bgpt\b|sora|\bo[1-9]\b", re.I)),
    ("Anthropic / Claude", re.compile(r"anthropic|claude", re.I)),
    ("Google / Gemini", re.compile(r"gemini|deepmind|gemma|\bgoogle ai\b|google deepmind", re.I)),
    ("Microsoft / Copilot", re.compile(r"copilot|azure openai|\bphi-?\d|microsoft ai", re.I)),
    ("Meta / Llama", re.compile(r"llama|meta ai", re.I)),
    ("xAI / Grok", re.compile(r"\bxai\b|\bgrok\b", re.I)),
    ("阿里 / 通义千问", re.compile(r"qwen|通义|alibaba", re.I)),
    ("DeepSeek", re.compile(r"deepseek", re.I)),
    ("Mistral", re.compile(r"mistral", re.I)),
    ("NVIDIA", re.compile(r"nvidia", re.I)),
    ("Amazon / AWS", re.compile(r"\baws\b|amazon|bedrock", re.I)),
    ("Hugging Face", re.compile(r"hugging\s?face", re.I)),
]
CORE_VENDORS = {
    "OpenAI / GPT",
    "Anthropic / Claude",
    "Google / Gemini",
    "Microsoft / Copilot",
    "Meta / Llama",
    "xAI / Grok",
    "阿里 / 通义千问",
    "DeepSeek",
    "Mistral",
}
SOURCE_VENDORS = {
    "openai-news": "OpenAI / GPT",
    "anthropic-news": "Anthropic / Claude",
    "google-ai": "Google / Gemini",
    "deepmind": "Google / Gemini",
    "qwen": "阿里 / 通义千问",
}

FEEDS = [
    {
        "id": "openai-news",
        "name": "OpenAI News",
        "kind": "official",
        "url": "https://openai.com/news/rss.xml",
        "filter_ai": False,
    },
    {
        "id": "google-ai",
        "name": "Google AI Blog",
        "kind": "official",
        "url": "https://blog.google/technology/ai/rss/",
        "filter_ai": False,
    },
    {
        "id": "deepmind",
        "name": "Google DeepMind Blog",
        "kind": "official",
        "url": "https://deepmind.google/blog/rss.xml",
        "filter_ai": False,
    },
    {
        "id": "google-developers",
        "name": "Google Developers Blog",
        "kind": "official",
        "url": "https://developers.googleblog.com/rss/",
        "filter_ai": True,
    },
    {
        "id": "huggingface",
        "name": "Hugging Face Blog",
        "kind": "official",
        "url": "https://huggingface.co/blog/feed.xml",
        "filter_ai": False,
    },
    {
        "id": "qwen",
        "name": "Qwen Blog",
        "kind": "official",
        "url": "https://qwenlm.github.io/blog/index.xml",
        "filter_ai": False,
    },
    {
        "id": "azure",
        "name": "Microsoft Azure Blog",
        "kind": "official",
        "url": "https://azure.microsoft.com/en-us/blog/feed/",
        "filter_ai": True,
    },
    {
        "id": "github-changelog",
        "name": "GitHub Changelog",
        "kind": "official",
        "url": "https://github.blog/changelog/feed/",
        "filter_ai": True,
    },
    {
        "id": "nvidia",
        "name": "NVIDIA Blog",
        "kind": "official",
        "url": "https://blogs.nvidia.com/feed/",
        "filter_ai": True,
    },
    {
        "id": "aws-ml",
        "name": "AWS Machine Learning Blog",
        "kind": "official",
        "url": "https://aws.amazon.com/blogs/machine-learning/feed/",
        "filter_ai": False,
    },
    {
        "id": "meta-engineering",
        "name": "Meta Engineering",
        "kind": "official",
        "url": "https://engineering.fb.com/feed/",
        "filter_ai": True,
    },
    {
        "id": "verge-ai",
        "name": "The Verge AI",
        "kind": "press",
        "url": "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml",
        "filter_ai": False,
    },
    {
        "id": "techcrunch-ai",
        "name": "TechCrunch AI",
        "kind": "press",
        "url": "https://techcrunch.com/category/artificial-intelligence/feed/",
        "filter_ai": False,
    },
    {
        "id": "wired-ai",
        "name": "WIRED AI",
        "kind": "press",
        "url": "https://www.wired.com/feed/tag/ai/latest/rss",
        "filter_ai": False,
    },
    {
        "id": "mit-tr-ai",
        "name": "MIT Technology Review AI",
        "kind": "press",
        "url": "https://www.technologyreview.com/topic/artificial-intelligence/feed",
        "filter_ai": False,
    },
    {
        "id": "nyt-tech",
        "name": "New York Times Technology",
        "kind": "press",
        "url": "https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml",
        "filter_ai": True,
    },
    {
        "id": "bbc-tech",
        "name": "BBC Technology",
        "kind": "press",
        "url": "https://feeds.bbci.co.uk/news/technology/rss.xml",
        "filter_ai": True,
    },
    {
        "id": "ars",
        "name": "Ars Technica",
        "kind": "press",
        "url": "https://feeds.arstechnica.com/arstechnica/technology-lab",
        "filter_ai": True,
    },
    {
        "id": "arxiv-ai",
        "name": "arXiv cs.AI",
        "kind": "preprint",
        "url": "https://export.arxiv.org/rss/cs.AI",
        "filter_ai": False,
    },
    {
        "id": "arxiv-cl",
        "name": "arXiv cs.CL",
        "kind": "preprint",
        "url": "https://export.arxiv.org/rss/cs.CL",
        "filter_ai": False,
    },
]

ANTHROPIC_SITEMAP = "https://www.anthropic.com/sitemap.xml"
TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    context = ssl.create_default_context()
    with urllib.request.urlopen(req, timeout=TIMEOUT, context=context) as resp:
        data = resp.read()
        encoding = (resp.headers.get("Content-Encoding") or "").lower()
    if encoding == "gzip" or data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    return data


def fetch_text(url: str) -> str:
    return fetch_bytes(url).decode("utf-8", "replace")


def strip_html(value: str) -> str:
    text = unescape(TAG_RE.sub(" ", value or ""))
    return WS_RE.sub(" ", text).strip()


def parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    raw = value.strip()
    if not raw:
        return None
    try:
        dt = parsedate_to_datetime(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except (TypeError, ValueError, IndexError):
        pass
    iso = raw.replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(iso)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except ValueError:
        pass
    for fmt in ("%Y-%m-%d", "%Y/%m/%d"):
        try:
            return datetime.strptime(raw[:10], fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


def normalize_url(url: str) -> str:
    parsed = urlparse(url.strip())
    path = parsed.path.rstrip("/") or "/"
    return urlunparse((parsed.scheme.lower(), parsed.netloc.lower(), path, "", "", ""))


def child_text(node: ET.Element, names: tuple[str, ...]) -> str:
    for child in list(node):
        if local_name(child.tag) in names and (child.text or "").strip():
            return child.text.strip()
    return ""


def child_link(node: ET.Element) -> str:
    for child in list(node):
        if local_name(child.tag) != "link":
            continue
        href = (child.get("href") or "").strip()
        rel = child.get("rel")
        if href and rel in (None, "alternate"):
            return href
        if (child.text or "").strip():
            return child.text.strip()
    guid = child_text(node, ("guid", "id"))
    if guid.startswith("http"):
        return guid
    return ""


def parse_feed(xml_bytes: bytes) -> list[dict]:
    root = ET.fromstring(xml_bytes)
    items = []
    for node in root.iter():
        if local_name(node.tag) not in {"item", "entry"}:
            continue
        title = strip_html(child_text(node, ("title",)))
        link = child_link(node)
        published_raw = child_text(node, ("pubDate", "published", "updated", "date"))
        summary = strip_html(
            child_text(node, ("description", "summary", "content", "encoded"))
        )
        items.append(
            {
                "title": title,
                "url": link,
                "published_raw": published_raw,
                "published": parse_datetime(published_raw),
                "summary": summary[:400],
            }
        )
    return items


def detect_vendors(text: str) -> list[str]:
    found = []
    for name, pattern in VENDOR_PATTERNS:
        if pattern.search(text):
            found.append(name)
    return found


def in_window(published: datetime | None, start: datetime, end: datetime) -> bool:
    if published is None:
        return False
    return start <= published.astimezone(start.tzinfo) <= end


def looks_like_ai(item: dict, source: dict) -> bool:
    if not source["filter_ai"]:
        return True
    blob = " ".join([item.get("title") or "", item.get("summary") or "", item.get("url") or ""])
    return bool(AI_HINTS.search(blob))


def make_item(source: dict, raw: dict) -> dict | None:
    url = (raw.get("url") or "").strip()
    title = (raw.get("title") or "").strip()
    if not url or not title:
        return None
    published = raw.get("published")
    blob = " ".join([title, raw.get("summary") or "", url])
    vendors = detect_vendors(blob)
    source_vendor = SOURCE_VENDORS.get(source["id"])
    if source_vendor and source_vendor not in vendors:
        vendors.insert(0, source_vendor)
    return {
        "title": title,
        "url": url,
        "published": published.isoformat() if published else "",
        "published_raw": raw.get("published_raw") or "",
        "source": source["name"],
        "source_id": source["id"],
        "source_kind": source["kind"],
        "vendors": vendors,
        "core_vendor": any(name in CORE_VENDORS for name in vendors),
        "summary": raw.get("summary") or "",
        "reliable": source["kind"] in {"official", "press", "preprint"},
        "needs_page_check": True,
    }


ARXIV_API = {
    "arxiv-ai": "https://export.arxiv.org/api/query?search_query=cat:cs.AI&start=0&max_results=40&sortBy=submittedDate&sortOrder=descending",
    "arxiv-cl": "https://export.arxiv.org/api/query?search_query=cat:cs.CL&start=0&max_results=40&sortBy=submittedDate&sortOrder=descending",
}


def collect_source_items(source: dict, parsed: list[dict], start: datetime, end: datetime) -> list[dict]:
    items = []
    for raw in parsed:
        if not looks_like_ai(raw, source):
            continue
        if not in_window(raw.get("published"), start, end):
            continue
        item = make_item(source, raw)
        if item:
            items.append(item)
    return items


def fetch_feed_source(
    source: dict, start: datetime, end: datetime, max_arxiv: int
) -> tuple[list[dict], str | None]:
    try:
        parsed = parse_feed(fetch_bytes(source["url"]))
    except (urllib.error.URLError, TimeoutError, ET.ParseError, OSError, gzip.BadGzipFile) as exc:
        parsed = []
        rss_error = f"{source['name']}: {exc}"
    else:
        rss_error = None

    if source["id"] in ARXIV_API and not parsed:
        try:
            parsed = parse_feed(fetch_bytes(ARXIV_API[source["id"]]))
            rss_error = None
        except (urllib.error.URLError, TimeoutError, ET.ParseError, OSError, gzip.BadGzipFile) as exc:
            return [], rss_error or f"{source['name']}: {exc}"

    if rss_error and not parsed:
        return [], rss_error

    items = collect_source_items(source, parsed, start, end)
    if source["kind"] == "preprint":
        items.sort(key=lambda item: item.get("published") or "", reverse=True)
        preferred = [item for item in items if item["core_vendor"]]
        rest = [item for item in items if not item["core_vendor"]]
        items = (preferred + rest)[:max_arxiv]
        items.sort(key=lambda item: item.get("published") or "")
    return items, None


def anthropic_page_meta(url: str) -> dict:
    html = fetch_text(url)
    title = ""
    published_raw = ""
    for pattern in (
        r'property="og:title"\s+content="([^"]+)"',
        r"<title>(.*?)</title>",
    ):
        match = re.search(pattern, html, re.I | re.S)
        if match:
            title = strip_html(match.group(1)).replace(" \\ Anthropic", "").strip()
            break
    for pattern in (
        r'property="article:published_time"\s+content="([^"]+)"',
        r'"datePublished"\s*:\s*"([^"]+)"',
        r'datetime="([^"]+)"',
    ):
        match = re.search(pattern, html, re.I)
        if match:
            published_raw = match.group(1)
            break
    summary_match = re.search(
        r'property="og:description"\s+content="([^"]+)"', html, re.I
    )
    return {
        "title": title,
        "url": url,
        "published_raw": published_raw,
        "published": parse_datetime(published_raw),
        "summary": strip_html(summary_match.group(1))[:400] if summary_match else "",
    }


def fetch_anthropic(start: datetime, end: datetime, max_pages: int) -> tuple[list[dict], str | None]:
    source = {
        "id": "anthropic-news",
        "name": "Anthropic News",
        "kind": "official",
    }
    try:
        root = ET.fromstring(fetch_bytes(ANTHROPIC_SITEMAP))
    except (urllib.error.URLError, TimeoutError, ET.ParseError, OSError, gzip.BadGzipFile) as exc:
        return [], f"Anthropic News: {exc}"

    candidates = []
    slack_start = start.timestamp() - 2 * 86400
    slack_end = end.timestamp() + 2 * 86400
    for node in root.iter():
        if local_name(node.tag) != "url":
            continue
        loc = child_text(node, ("loc",))
        lastmod = parse_datetime(child_text(node, ("lastmod",)))
        if "/news/" not in loc or loc.rstrip("/").endswith("/news"):
            continue
        if lastmod and not (slack_start <= lastmod.timestamp() <= slack_end):
            continue
        candidates.append((lastmod or datetime.min.replace(tzinfo=timezone.utc), loc))
    candidates.sort(reverse=True)

    items = []
    errors = []
    for _, loc in candidates[:max_pages]:
        try:
            raw = anthropic_page_meta(loc)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            errors.append(f"{loc}: {exc}")
            continue
        if not in_window(raw.get("published"), start, end):
            continue
        item = make_item(source, raw)
        if item:
            items.append(item)
    error = None
    if errors and not items:
        error = "Anthropic News: " + "; ".join(errors[:3])
    elif errors:
        error = "Anthropic News 部分页面未打开：" + "; ".join(errors[:3])
    return items, error


def dedupe(items: list[dict]) -> list[dict]:
    seen = set()
    unique = []
    for item in items:
        key = normalize_url(item["url"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(item)
    return unique


def load_window(args: argparse.Namespace) -> tuple[datetime, datetime, dict]:
    tz = ZoneInfo(args.tz)
    if args.window_json:
        payload = json.loads(Path(args.window_json).read_text(encoding="utf-8"))
        start = datetime.fromisoformat(payload["start"])
        end = datetime.fromisoformat(payload["end"])
        return start, end, payload
    if not args.start or not args.end:
        raise ValueError("需要 --window-json，或同时给出 --start 和 --end")
    start = datetime.fromisoformat(args.start)
    end = datetime.fromisoformat(args.end)
    if start.tzinfo is None:
        start = start.replace(tzinfo=tz)
    if end.tzinfo is None:
        end = end.replace(tzinfo=tz)
    payload = {
        "start": start.isoformat(),
        "end": end.isoformat(),
        "timezone": args.tz,
    }
    return start, end, payload


def render(report: dict) -> str:
    lines = [
        "# AI 新闻候选",
        "",
        f"窗口：{report['window'].get('start')} → {report['window'].get('end')}",
        f"候选：{report['item_count']} 条",
        f"失败来源：{len(report['failed_sources'])}",
        "",
    ]
    if report["failed_sources"]:
        lines.append("## 未取到的来源")
        lines.append("")
        for item in report["failed_sources"]:
            lines.append(f"- {item}")
        lines.append("")
    lines.append("## 条目")
    lines.append("")
    if not report["items"]:
        lines.append("无")
    for item in report["items"]:
        vendors = "、".join(item["vendors"]) if item["vendors"] else "未归入主流厂商"
        lines.append(
            f"- {item['published'] or '日期不明'} | {item['source_kind']} | {item['source']} | {vendors}"
        )
        lines.append(f"  {item['title']}")
        lines.append(f"  {item['url']}")
    lines.append("")
    lines.append("以上只是检索候选。写成已确认新闻前，必须打开原文链接核对。")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="按时间窗口检索 AI 新闻候选")
    parser.add_argument("--window-json", help="resolve_window.py --json 的输出文件")
    parser.add_argument("--start", help="窗口起点，ISO 时间")
    parser.add_argument("--end", help="窗口终点，ISO 时间")
    parser.add_argument("--tz", default="Asia/Shanghai")
    parser.add_argument("--max-anthropic-pages", type=int, default=40)
    parser.add_argument("--max-arxiv", type=int, default=8)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    try:
        start, end, window = load_window(args)
    except (OSError, ValueError, json.JSONDecodeError, KeyError) as exc:
        print(str(exc), file=sys.stderr)
        return 2

    items: list[dict] = []
    failed: list[str] = []
    anthropic_items, anthropic_error = fetch_anthropic(start, end, args.max_anthropic_pages)
    items.extend(anthropic_items)
    if anthropic_error:
        failed.append(anthropic_error)

    for source in FEEDS:
        got, error = fetch_feed_source(source, start, end, args.max_arxiv)
        items.extend(got)
        if error:
            failed.append(error)

    items = dedupe(items)
    items.sort(key=lambda item: item.get("published") or "", reverse=False)
    report = {
        "window": window,
        "item_count": len(items),
        "items": items,
        "failed_sources": failed,
        "note": "候选不等于已确认新闻。没有打开的原文，不得写成已确认。",
    }
    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    else:
        sys.stdout.write(render(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
