#!/usr/bin/env python3
"""Sync Claude updates into data.json with Traditional Chinese summaries.

Sources:
1. Main site changelog (`claude-changelog`):
   - Official RSS feed: https://claude.com/changelog/rss.xml
   - Official changelog index: https://claude.com/changelog
2. Claude Code release notes (`claude-code-changelog`):
   - Official changelog Markdown discovered via https://code.claude.com/docs/llms.txt
     (default: https://code.claude.com/docs/en/changelog.md)
3. Claude Code Docs Diff (`claude-code-docs`):
   - Official documentation index: https://code.claude.com/docs/llms.txt
   - Diffed against state/known_docs_urls.json to track newly added documentation pages
4. claude.dev Blog (`claude-dev-blog`):
   - Official RSS feed: https://claude.dev/rss.xml
   - Diffed against state/known_claude_dev_urls.json with full zh-TW translation + SVG diagram
5. Claude Resources (`claude-resources`):
   - Articles: https://claude.com/resources/articles/rss.xml + https://claude.com/resources/articles
   - Guides: https://claude.com/resources/guides (Sanity RSC full chapters + publishedDate)
   - Webinars: https://claude.com/resources/webinars/rss.xml + https://claude.com/resources/webinars
   - Diffed against state/known_claude_resources_urls.json with full zh-TW translation + SVG diagram

Summarization:
- Local Claude Code CLI (Claude Pro/Max subscription, $0 API cost) via JSON Schema
- Optional Anthropic Claude API via forced Tool Use

Notification:
- Telegram Bot API with source labels (only when >= 1 new item is added and not --dry-run)
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import html
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urljoin, urlparse

import feedparser
import requests
from bs4 import BeautifulSoup

DEFAULT_RSS_URL = "https://claude.com/changelog/rss.xml"
CHANGELOG_INDEX_URL = "https://claude.com/changelog"
CLAUDE_CODE_LLMS_TXT_URL = "https://code.claude.com/docs/llms.txt"
DEFAULT_CLAUDE_CODE_CHANGELOG_MD_URL = "https://code.claude.com/docs/en/changelog.md"
CLAUDE_CODE_CHANGELOG_WEB_URL = "https://code.claude.com/docs/en/changelog"
CLAUDE_DEV_RSS_URL = "https://claude.dev/rss.xml"
CLAUDE_RESOURCES_URL = "https://claude.com/resources"
CLAUDE_RESOURCES_ARTICLES_URL = "https://claude.com/resources/articles"
CLAUDE_RESOURCES_ARTICLES_RSS_URL = "https://claude.com/resources/articles/rss.xml"
CLAUDE_RESOURCES_GUIDES_URL = "https://claude.com/resources/guides"
CLAUDE_RESOURCES_WEBINARS_URL = "https://claude.com/resources/webinars"
CLAUDE_RESOURCES_WEBINARS_RSS_URL = "https://claude.com/resources/webinars/rss.xml"
INITIAL_SEED_DOC_URL = "https://code.claude.com/docs/en/eval-builder"
DEFAULT_CLAUDE_CODE_LIMIT = 5
DEFAULT_CLAUDE_DEV_LIMIT = 5
DEFAULT_CLAUDE_RESOURCES_LIMIT = 30
DEFAULT_ANTHROPIC_MODEL = "claude-sonnet-5-5"
DEFAULT_CLAUDE_CLI_MODEL = "sonnet"
VALID_STATUSES = ["GA", "Beta", "整合上線", "退役", "改版", "政策更新", "教學指南"]
TAIPEI_TZ = timezone(timedelta(hours=8))

SOURCE_CLAUDE_CHANGELOG = "claude-changelog"
SOURCE_CLAUDE_CODE_CHANGELOG = "claude-code-changelog"
SOURCE_CLAUDE_CODE_DOCS = "claude-code-docs"
SOURCE_CLAUDE_DEV_BLOG = "claude-dev-blog"
SOURCE_CLAUDE_RESOURCES = "claude-resources"

SOURCE_NOTIFY_LABELS = {
    SOURCE_CLAUDE_CHANGELOG: "主站日誌",
    SOURCE_CLAUDE_CODE_CHANGELOG: "Claude Code",
    SOURCE_CLAUDE_CODE_DOCS: "Claude Code Docs",
    SOURCE_CLAUDE_DEV_BLOG: "Claude 實戰教學",
    SOURCE_CLAUDE_RESOURCES: "Claude 官方資源",
}

REQUEST_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; ClaudeChangelogTracker/1.0; "
        "+https://claude.com/changelog)"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

SUMMARY_TOOL = {
    "name": "record_changelog_summary",
    "description": "Record a structured Traditional Chinese summary of a Claude changelog entry.",
    "input_schema": {
        "type": "object",
        "properties": {
            "status": {
                "type": "string",
                "enum": VALID_STATUSES,
                "description": (
                    "發佈狀態枚舉值：GA（正式全面開放）、Beta（測試版／公開預覽）、"
                    "整合上線（新功能上線或產品整併）、退役（功能停用／下線）、"
                    "改版（介面或指標／架構調整）、政策更新（安全、合規或使用政策調整）、"
                    "教學指南（claude.dev 或 claude.com/resources 等官方實戰指南、Playbook、案例解析、研討會或工程教學文章）。"
                ),
            },
            "tags": {
                "type": "array",
                "items": {"type": "string"},
                "minItems": 2,
                "maxItems": 6,
                "description": (
                    "2 到 6 個精準標籤，優先保留官方原文專有名詞（如 Artifacts、Claude Code、"
                    "Enterprise、API、CMEK、Slack、Cowork、Admin controls 等）。"
                ),
            },
            "summary": {
                "type": "string",
                "description": (
                    "核心功能與解決的問題：2~3 句精煉且具深度的繁體中文說明，保留專有名詞原文。"
                ),
            },
            "mechanism": {
                "type": "string",
                "description": (
                    "運作機制、技術細節與變更範圍：以繁體中文具體說明底層行為、互動流程、限制或影響範圍。"
                ),
            },
            "plans": {
                "type": "string",
                "description": (
                    "適用方案與對象：以繁體中文與官方方案名稱清楚標示（如 Free / Pro / Max / Ultra / "
                    "Team / Enterprise / API / AWS GovCloud 等）。若原文未明說，依據中繼資料合理推斷並註明。"
                ),
            },
            "setup": {
                "type": "string",
                "description": (
                    "啟用方式、設定路徑或遷移注意事項：以繁體中文說明如何開啟、管理員設定位置、指令或下線遷移步驟；"
                    "若為自動生效則明確說明。"
                ),
            },
        },
        "required": ["status", "tags", "summary", "mechanism", "plans", "setup"],
    },
}

SYSTEM_PROMPT = """你是一位資深的 AI 產品與企業架構技術編輯，負責將 Anthropic 官方 Claude Changelog 更新整理為高品質的「繁體中文深度摘要」。

撰寫規範：
1. 所有說明欄位一律使用台灣慣用的**繁體中文**（例如：介面、外掛、權限、專案、設定、快取、部署、預設、封存）。
2. 嚴格保留官方專有名詞、產品名稱、技術縮寫與方案名稱原文，不要強行翻譯，例如：Artifacts、Claude Code、Claude Cowork、Claude Design、Claude Duet、Claude Tag、CMEK、IP Allowlist API、Security Center、Async tools、Workload Authorization Grant、Plugins API、GA、Beta、Free、Pro、Max、Ultra、Team、Enterprise、API、VS Code、SharePoint、OneNote、QuickBooks、Microsoft 365。
3. 忠於原文事實，不捏造未提及的數字、路徑或方案限制；若細節篇幅簡短，請從原文與頁面中繼資料（Product / Feature / Account type / Related links）整理出最實用的背景與操作資訊。
4. 語氣專業、清晰、精實，方便工程師、產品經理與企業管理員快速掌握影響範圍與行動項目。
5. 務必呼叫 `record_changelog_summary` 工具回傳結構化結果。"""


@dataclass
class CandidateEntry:
    url: str
    guid: str
    title: str
    hint_date: str | None  # YYYY-MM-DD (best-effort prior to detail fetch)
    source_order: int


def normalize_url(url: str) -> str:
    """Normalize a changelog URL for reliable deduplication."""
    raw = (url or "").strip()
    if not raw:
        return ""
    parsed = urlparse(raw)
    scheme = parsed.scheme or "https"
    netloc = parsed.netloc.lower() or "claude.com"
    path = parsed.path.rstrip("/")
    if netloc in {"www.youtube.com", "youtube.com", "m.youtube.com"} and path == "/watch":
        video_ids = parse_qs(parsed.query).get("v")
        if video_ids and video_ids[0]:
            return f"{scheme}://{netloc}{path}?v={video_ids[0]}"
    return f"{scheme}://{netloc}{path}"


def extract_slug(url: str) -> str:
    path = urlparse(url).path.rstrip("/")
    slug = path.split("/")[-1] if "/" in path else path
    slug = re.sub(r"[^a-zA-Z0-9-]+", "-", slug).strip("-").lower()
    return slug or "update"


def parse_human_date(text: str) -> str | None:
    """Parse display dates such as 'Dec 14, 2026' or 'December 14, 2026' -> 'YYYY-MM-DD'."""
    cleaned = re.sub(r"\s+", " ", (text or "").strip())
    for fmt in ("%b %d, %Y", "%B %d, %Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(cleaned, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def parse_rss_date(entry: Any) -> str | None:
    pub = entry.get("published") or entry.get("updated") or ""
    if pub:
        try:
            dt = parsedate_to_datetime(pub)
            return dt.astimezone(timezone.utc).strftime("%Y-%m-%d")
        except Exception:
            pass
    parsed = entry.get("published_parsed") or entry.get("updated_parsed")
    if parsed:
        try:
            return f"{parsed.tm_year:04d}-{parsed.tm_mon:02d}-{parsed.tm_mday:02d}"
        except Exception:
            pass
    return None


def fetch_rss_candidates(session: requests.Session, rss_url: str) -> list[CandidateEntry]:
    resp = session.get(rss_url, timeout=30)
    resp.raise_for_status()
    feed = feedparser.parse(resp.content)
    candidates: list[CandidateEntry] = []
    for idx, entry in enumerate(feed.entries):
        link = normalize_url(entry.get("link") or entry.get("id") or "")
        guid = normalize_url(entry.get("id") or entry.get("guid") or link)
        if not link and not guid:
            continue
        candidates.append(
            CandidateEntry(
                url=link or guid,
                guid=guid or link,
                title=(entry.get("title") or "").strip(),
                hint_date=parse_rss_date(entry),
                source_order=idx,
            )
        )
    return candidates


def fetch_index_candidates(
    session: requests.Session,
    since_date: date | None,
    max_pages: int = 10,
) -> list[CandidateEntry]:
    """Fetch changelog entries from the official paginated HTML index.

    Page 1 is always checked to cover newly published posts that may not yet
    appear in the cached RSS XML. When --since is provided, pagination continues
    until entries fall earlier than --since (or max_pages is reached).
    """
    candidates: list[CandidateEntry] = []
    seen_urls: set[str] = set()
    order = 0

    for page in range(1, max_pages + 1):
        url = CHANGELOG_INDEX_URL if page == 1 else f"{CHANGELOG_INDEX_URL}?page={page}"
        resp = session.get(url, timeout=30)
        if resp.status_code == 404:
            break
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        articles = soup.select("article[data-post]")
        if not articles:
            break

        page_dates: list[date] = []
        new_on_page = 0
        for art in articles:
            link_el = art.select_one('h2 a[href*="/changelog/"]') or art.select_one(
                'a[href^="/changelog/"]'
            )
            if not link_el:
                continue
            href = link_el.get("href", "")
            full_url = normalize_url(urljoin(CHANGELOG_INDEX_URL, href))
            if not full_url or full_url in seen_urls:
                continue
            seen_urls.add(full_url)
            new_on_page += 1

            date_el = art.select_one('[class*="postDate"]')
            parsed_date = parse_human_date(date_el.get_text(" ", strip=True) if date_el else "")
            if parsed_date:
                page_dates.append(date.fromisoformat(parsed_date))

            candidates.append(
                CandidateEntry(
                    url=full_url,
                    guid=full_url,
                    title=link_el.get_text(" ", strip=True),
                    hint_date=parsed_date,
                    source_order=order,
                )
            )
            order += 1

        # Stop after page 1 during normal incremental runs without --since
        if since_date is None:
            break

        # Stop if no new items appeared or oldest item on this page is older than since_date
        if new_on_page == 0:
            break
        if page_dates and min(page_dates) < since_date:
            break

        next_link = soup.select_one(f'a[href*="page={page + 1}"]')
        if not next_link:
            break

    return candidates


def merge_candidates(
    index_candidates: list[CandidateEntry],
    rss_candidates: list[CandidateEntry],
) -> list[CandidateEntry]:
    """Merge HTML index and RSS candidates, deduplicating by canonical URL / GUID."""
    merged: dict[str, CandidateEntry] = {}
    ordered_keys: list[str] = []

    # Index candidates preserve the exact display ordering and dates on claude.com/changelog
    for c in index_candidates:
        key = c.url or c.guid
        if key not in merged:
            merged[key] = c
            ordered_keys.append(key)

    for c in rss_candidates:
        key = c.url or c.guid
        if key not in merged:
            merged[key] = c
            ordered_keys.append(key)
        else:
            existing = merged[key]
            if not existing.hint_date and c.hint_date:
                existing.hint_date = c.hint_date
            if not existing.title and c.title:
                existing.title = c.title

    return [merged[k] for k in ordered_keys]


def normalize_doc_url(url: str) -> str:
    """Normalize a Claude Code docs URL to its canonical browser URL (without .md suffix)."""
    norm = normalize_url(url)
    if norm.endswith(".md"):
        norm = norm[:-3]
    return norm


def item_dedup_key(item: dict[str, Any]) -> str:
    """Return the unique deduplication key for a data.json item across all sources."""
    source = item.get("source") or SOURCE_CLAUDE_CHANGELOG
    if source == SOURCE_CLAUDE_CODE_CHANGELOG and item.get("id"):
        return str(item["id"])
    url_key = normalize_doc_url(item.get("url", "")) if source == SOURCE_CLAUDE_CODE_DOCS else normalize_url(item.get("url", ""))
    return url_key or str(item.get("id", ""))


def strip_markdown_frontmatter(md_text: str) -> str:
    """Strip YAML frontmatter and boilerplate Documentation Index callout from docs Markdown."""
    text = md_text.lstrip()
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            text = parts[2].lstrip()
    text = re.sub(
        r"^>\s*##\s*Documentation Index\s*\n(?:>.*\n)*\s*",
        "",
        text,
        flags=re.M,
    )
    return text.strip()


def fetch_llms_txt_entries(
    session: requests.Session,
    llms_txt_url: str = CLAUDE_CODE_LLMS_TXT_URL,
) -> tuple[list[dict[str, str]], str]:
    """Parse https://code.claude.com/docs/llms.txt and return (doc_entries, changelog_md_url)."""
    resp = session.get(llms_txt_url, timeout=30)
    resp.raise_for_status()

    entries: list[dict[str, str]] = []
    seen: set[str] = set()
    changelog_md_url = DEFAULT_CLAUDE_CODE_CHANGELOG_MD_URL

    # Matches: - [Title](https://code.claude.com/docs/en/foo.md): Optional description
    pattern = re.compile(
        r"^\s*-\s+\[([^\]]+)\]\((https?://[^)\s]+)\)(?::\s*(.*))?$",
        re.M,
    )
    for m in pattern.finditer(resp.text):
        title = m.group(1).strip()
        raw_url = m.group(2).strip()
        desc = (m.group(3) or "").strip()
        canonical = normalize_doc_url(raw_url)
        if not canonical or canonical in seen:
            continue
        seen.add(canonical)
        if canonical.endswith("/changelog"):
            changelog_md_url = raw_url if raw_url.endswith(".md") else f"{canonical}.md"
        entries.append(
            {
                "title": title,
                "url": canonical,
                "md_url": raw_url if raw_url.endswith(".md") else f"{canonical}.md",
                "description": desc,
            }
        )

    return entries, changelog_md_url


def parse_version_tuple(version_str: str) -> tuple[int, ...]:
    nums = [int(p) for p in re.findall(r"\d+", version_str)]
    return tuple(nums) if nums else (0,)


def fetch_claude_code_changelog_details(
    session: requests.Session,
    changelog_md_url: str,
    existing_ids: set[str],
    initial_limit: int = DEFAULT_CLAUDE_CODE_LIMIT,
) -> list[dict[str, Any]]:
    """Parse Claude Code changelog Markdown by version blocks and return new version details.

    Order-independent: after initial seeding, compares semantic versions against the
    minimum tracked version rather than breaking on the first known entry, so out-of-order
    or patch releases inserted below a newer version are never missed.
    """
    resp = session.get(changelog_md_url, timeout=30)
    resp.raise_for_status()
    text = strip_markdown_frontmatter(resp.text)

    matches = list(re.finditer(r"^\*\*(\d+\.\d+\.\d+)\*\*\s*$", text, re.M))
    if not matches:
        matches = list(re.finditer(r"^##\s+v?(\d+\.\d+\.\d+)\b.*$", text, re.M))

    tracked_versions = [
        parse_version_tuple(eid.removeprefix("claude-code-v"))
        for eid in existing_ids
        if eid.startswith("claude-code-v")
    ]
    min_tracked_version = min(tracked_versions) if tracked_versions else None
    max_scan = min(len(matches), 30 if min_tracked_version else initial_limit)

    new_details: list[dict[str, Any]] = []
    today_str = datetime.now(TAIPEI_TZ).strftime("%Y-%m-%d")

    for idx in range(max_scan):
        m = matches[idx]
        version = m.group(1).strip()
        item_id = f"claude-code-v{version}"

        if item_id in existing_ids:
            continue
        if min_tracked_version is not None and parse_version_tuple(version) < min_tracked_version:
            continue

        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        block = text[start:end].strip()
        block_lines = [ln.strip() for ln in block.splitlines() if ln.strip()]

        parsed_date = None
        if block_lines:
            parsed_date = parse_human_date(block_lines[0])
        final_date = parsed_date or today_str

        # Keep body concise enough for fast high-signal summarization while preserving Added/Changed
        body_excerpt = block[:28000]
        if len(block) > 28000:
            body_excerpt += "\n\n...（其餘細節修復項目略，請見完整版本日誌）"

        anchor = version.replace(".", "-")
        new_details.append(
            {
                "id": item_id,
                "source": SOURCE_CLAUDE_CODE_CHANGELOG,
                "url": f"{CLAUDE_CODE_CHANGELOG_WEB_URL}#{anchor}",
                "guid": item_id,
                "date": final_date,
                "title": f"Claude Code v{version}",
                "lead": f"Claude Code v{version} 版本更新日誌（{final_date}）",
                "meta": {
                    "Product": ["Claude Code"],
                    "Surface": ["CLI", "IDE", "Desktop", "Web"],
                    "Version": [f"v{version}"],
                },
                "body": body_excerpt,
                "required_tags": ["Claude Code", "CLI"],
            }
        )

    return new_details


def load_url_state(state_path: Path) -> set[str] | None:
    """Return known canonical URLs from a JSON state file, or None if not initialized yet."""
    if not state_path.exists():
        return None
    with state_path.open("r", encoding="utf-8") as f:
        raw = json.load(f)
    urls = raw.get("urls", []) if isinstance(raw, dict) else []
    return {normalize_doc_url(u) for u in urls if u}


def save_url_state(state_path: Path, urls: set[str], source_url: str, now_iso: str) -> None:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "updated_at": now_iso,
        "source_url": source_url,
        "urls": sorted(urls),
    }
    tmp_path = state_path.with_suffix(".json.tmp")
    with tmp_path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
        f.write("\n")
    tmp_path.replace(state_path)


def load_known_docs_state(state_path: Path) -> set[str] | None:
    return load_url_state(state_path)


def save_known_docs_state(state_path: Path, urls: set[str], llms_txt_url: str, now_iso: str) -> None:
    save_url_state(state_path, urls, llms_txt_url, now_iso)


def fetch_doc_page_detail(
    session: requests.Session,
    entry: dict[str, str],
    today_str: str,
) -> dict[str, Any]:
    """Fetch full Markdown (fallback HTML) for a newly discovered Claude Code documentation page."""
    body_text = ""
    title = entry["title"]

    md_resp = session.get(entry["md_url"], timeout=30)
    if md_resp.status_code == 200 and md_resp.text.strip():
        cleaned = strip_markdown_frontmatter(md_resp.text)
        h1_match = re.search(r"^#\s+(.+)$", cleaned, re.M)
        if h1_match:
            title = h1_match.group(1).strip()
        body_text = cleaned[:28000]
    else:
        html_resp = session.get(entry["url"], timeout=30)
        html_resp.raise_for_status()
        soup = BeautifulSoup(html_resp.text, "html.parser")
        main = soup.find("main") or soup.find("article") or soup
        h1 = main.find("h1")
        if h1 and h1.get_text(" ", strip=True):
            title = h1.get_text(" ", strip=True)
        body_text = main.get_text("\n", strip=True)[:28000]

    slug = extract_slug(entry["url"])
    return {
        "id": f"{today_str}-docs-{slug}",
        "source": SOURCE_CLAUDE_CODE_DOCS,
        "url": entry["url"],
        "guid": entry["url"],
        "date": today_str,
        "title": title,
        "lead": entry.get("description", ""),
        "meta": {
            "Product": ["Claude Code"],
            "Source": ["Claude Code Docs (llms.txt)"],
        },
        "body": body_text or entry.get("description", "") or title,
        "required_tags": ["Claude Code Docs", "Claude Code"],
    }


def fetch_claude_dev_details(
    session: requests.Session,
    existing_keys: set[str],
    existing_ids: set[str],
    known_dev_urls: set[str] | None,
    initial_limit: int = DEFAULT_CLAUDE_DEV_LIMIT,
    backfill: bool = False,
    rss_url: str = CLAUDE_DEV_RSS_URL,
) -> tuple[list[dict[str, Any]], set[str]]:
    """Fetch articles from https://claude.dev/rss.xml using order-independent full-set URL diffing.

    Never assumes RSS or homepage entries are strictly sorted chronologically:
    - On first run (known_dev_urls is None), baselines ALL current RSS URLs in
      state/known_claude_dev_urls.json and ingests up to `initial_limit` newest uncollected items.
    - On subsequent runs, diffs the ENTIRE RSS URL set against known_dev_urls, so any newly
      published or inserted article at ANY position/date in the feed is reliably captured.
    - With --backfill-claude-dev, ignores known_dev_urls and ingests up to `initial_limit`
      uncollected articles from the full feed.
    """
    resp = session.get(rss_url, timeout=30)
    resp.raise_for_status()
    feed = feedparser.parse(resp.content)

    parsed_entries: list[tuple[str, str, Any]] = []
    all_current_urls: set[str] = set()
    seen_feed: set[str] = set()
    for entry in feed.entries:
        raw_link = entry.get("link") or entry.get("id") or ""
        canonical = normalize_url(raw_link)
        if not canonical or canonical in seen_feed:
            continue
        seen_feed.add(canonical)
        all_current_urls.add(canonical)
        slug = extract_slug(canonical)
        parsed_entries.append((canonical, slug, entry))

    candidates_to_fetch: list[tuple[str, str, Any]] = []
    if backfill:
        for canonical, slug, entry in parsed_entries:
            item_id = f"claude-dev-{slug}"
            if canonical in existing_keys or item_id in existing_ids:
                continue
            candidates_to_fetch.append((canonical, slug, entry))
            if len(candidates_to_fetch) >= initial_limit:
                break
        updated_known = (known_dev_urls or set()) | all_current_urls
    elif known_dev_urls is None:
        # First baseline: record all current URLs, ingest up to initial_limit not already in data.json
        already_collected_count = sum(1 for eid in existing_ids if eid.startswith("claude-dev-"))
        remaining_seed = max(0, initial_limit - already_collected_count)
        for canonical, slug, entry in parsed_entries:
            if len(candidates_to_fetch) >= remaining_seed:
                break
            item_id = f"claude-dev-{slug}"
            if canonical in existing_keys or item_id in existing_ids:
                continue
            candidates_to_fetch.append((canonical, slug, entry))
        updated_known = set(all_current_urls)
    else:
        # Order-independent full-set diff: check EVERY entry in the entire feed (no break!)
        for canonical, slug, entry in parsed_entries:
            item_id = f"claude-dev-{slug}"
            if canonical in known_dev_urls or canonical in existing_keys or item_id in existing_ids:
                continue
            candidates_to_fetch.append((canonical, slug, entry))
        updated_known = known_dev_urls | all_current_urls

    new_details: list[dict[str, Any]] = []
    today_str = datetime.now(TAIPEI_TZ).strftime("%Y-%m-%d")

    for canonical, slug, entry in candidates_to_fetch:
        raw_link = entry.get("link") or entry.get("id") or canonical
        item_id = f"claude-dev-{slug}"
        title = (entry.get("title") or slug).strip()
        pub_date = parse_rss_date(entry) or today_str
        lead = (entry.get("summary") or entry.get("description") or "").strip()
        author = (entry.get("author") or "").strip()
        categories = [
            str(t.get("term", "")).strip()
            for t in (entry.get("tags") or [])
            if str(t.get("term", "")).strip()
        ]
        category = categories[0] if categories else "Playbooks"

        md_url = f"{canonical}.md"
        raw_markdown = ""
        try:
            md_resp = session.get(md_url, timeout=30)
            if md_resp.status_code == 200 and len(md_resp.text.strip()) > 200:
                raw_markdown = md_resp.text.strip()
        except Exception:
            pass

        if not raw_markdown:
            html_resp = session.get(raw_link or canonical, timeout=30)
            html_resp.raise_for_status()
            soup = BeautifulSoup(html_resp.text, "html.parser")
            prose = soup.select_one(".prose") or soup.find("article") or soup.find("main") or soup
            for bad in prose.select("script, style, nav"):
                bad.decompose()
            raw_markdown = f"# {title}\n\n{prose.get_text('\n\n', strip=True)}"

        req_tags = ["Claude 教學"]
        if category and category not in req_tags:
            req_tags.append(category)

        new_details.append(
            {
                "id": item_id,
                "slug": slug,
                "source": SOURCE_CLAUDE_DEV_BLOG,
                "url": f"{canonical}/",
                "guid": canonical,
                "date": pub_date,
                "title": title,
                "lead": lead,
                "author": author,
                "category": category,
                "meta": {
                    "Source": ["claude.dev Blog"],
                    "Category": [category],
                    **({"Author": [author]} if author else {}),
                },
                "body": raw_markdown[:28000],
                "raw_markdown": raw_markdown,
                "required_tags": req_tags,
                "default_status": "教學指南",
            }
        )

    return new_details, updated_known


def _clean_inline_ws(text: str) -> str:
    return re.sub(r"[ \t\r\f\v]+", " ", text)


def _html_inline_to_markdown(node: Any, base_url: str) -> str:
    """Convert inline HTML children into clean Markdown text."""
    from bs4 import NavigableString, Tag

    parts: list[str] = []
    for child in node.children:
        if isinstance(child, NavigableString):
            txt = str(child)
            if txt:
                parts.append(txt)
            continue
        if not isinstance(child, Tag):
            continue
        name = child.name.lower()
        cls_str = " ".join(child.get("class") or []).lower()
        if name in ("script", "style", "noscript", "svg", "button", "form", "input", "select", "textarea"):
            continue
        if "sr-only" in cls_str or "visually-hidden" in cls_str:
            continue
        raw_txt = child.get_text(" ", strip=True)
        if raw_txt.lower() in ("(opens in new tab)", "opens in new tab", "copy link"):
            continue
        if name == "br":
            parts.append("  \n")
        elif name == "code":
            code_txt = child.get_text("", strip=False).strip()
            if code_txt:
                parts.append(f"`{code_txt}`")
        elif name in ("strong", "b"):
            inner = _clean_inline_ws(_html_inline_to_markdown(child, base_url)).strip()
            if inner:
                parts.append(f"**{inner}**")
        elif name in ("em", "i"):
            inner = _clean_inline_ws(_html_inline_to_markdown(child, base_url)).strip()
            if inner:
                parts.append(f"*{inner}*")
        elif name == "a":
            href = (child.get("href") or "").strip()
            inner = _clean_inline_ws(_html_inline_to_markdown(child, base_url)).strip()
            inner = re.sub(r"\s*\(opens in new tab\)\s*", "", inner, flags=re.I).strip()
            if not inner:
                continue
            if href and not href.startswith("#") and not href.lower().startswith("javascript:"):
                abs_href = urljoin(base_url, href)
                parts.append(f"[{inner}]({abs_href})")
            else:
                parts.append(inner)
        elif name == "img":
            src = (child.get("src") or "").strip()
            alt = re.sub(r"\s+", " ", (child.get("alt") or "").strip())
            if src:
                parts.append(f"\n\n![{alt}]({urljoin(base_url, src)})\n\n")
        else:
            parts.append(_html_inline_to_markdown(child, base_url))
    joined = "".join(parts)
    joined = re.sub(r"\s*\(opens in new tab\)\s*", " ", joined, flags=re.I)
    return joined


def html_fragment_to_markdown(container: Any, base_url: str) -> str:
    """Convert an HTML article/webinar rich-text container into clean GitHub-flavored Markdown."""
    from bs4 import Tag

    blocks: list[str] = []

    def _convert_table(table: Tag) -> str:
        rows: list[list[str]] = []
        for tr in table.find_all("tr"):
            cells = [
                _clean_inline_ws(_html_inline_to_markdown(td, base_url)).strip().replace("|", "\\|").replace("\n", " ")
                for td in tr.find_all(["th", "td"])
            ]
            if any(cells):
                rows.append(cells)
        if not rows:
            return ""
        col_count = max(len(r) for r in rows)
        norm_rows = [r + [""] * (col_count - len(r)) for r in rows]
        lines = [
            "| " + " | ".join(norm_rows[0]) + " |",
            "| " + " | ".join(["---"] * col_count) + " |",
        ]
        for r in norm_rows[1:]:
            lines.append("| " + " | ".join(r) + " |")
        return "\n".join(lines)

    def _convert_list(list_el: Tag, indent: int = 0) -> str:
        ordered = list_el.name.lower() == "ol"
        out_lines: list[str] = []
        idx = 1
        for li in list_el.find_all("li", recursive=False):
            prefix = f"{'  ' * indent}{idx}. " if ordered else f"{'  ' * indent}- "
            idx += 1
            nested_lists = li.find_all(["ul", "ol"], recursive=False)
            # Extract text excluding direct nested lists
            li_parts: list[str] = []
            for ch in li.children:
                if isinstance(ch, Tag) and ch.name.lower() in ("ul", "ol"):
                    continue
                if isinstance(ch, Tag) and ch.name.lower() == "p":
                    txt = _clean_inline_ws(_html_inline_to_markdown(ch, base_url)).strip()
                    if txt:
                        li_parts.append(txt)
                else:
                    if isinstance(ch, Tag):
                        txt = _clean_inline_ws(_html_inline_to_markdown(ch, base_url)).strip()
                    else:
                        txt = _clean_inline_ws(str(ch)).strip()
                    if txt:
                        li_parts.append(txt)
            line_txt = " ".join(p for p in li_parts if p).strip()
            if line_txt:
                out_lines.append(f"{prefix}{line_txt}")
            for sub in nested_lists:
                sub_md = _convert_list(sub, indent + 1)
                if sub_md:
                    out_lines.append(sub_md)
        return "\n".join(out_lines)

    def _walk(node: Tag) -> None:
        for child in node.children:
            if not isinstance(child, Tag):
                continue
            name = child.name.lower()
            cls_str = " ".join(child.get("class") or []).lower()
            if name in ("script", "style", "noscript", "nav", "form", "button", "svg"):
                continue
            if any(skip in cls_str for skip in ("relatedposts", "newsletter", "share", "toc", "chapternav", "marginalia")):
                continue
            if name in ("h1", "h2", "h3", "h4"):
                level = int(name[1])
                txt = _clean_inline_ws(_html_inline_to_markdown(child, base_url)).strip()
                if txt:
                    blocks.append(f"{'#' * level} {txt}")
            elif name == "p":
                txt = _clean_inline_ws(_html_inline_to_markdown(child, base_url)).strip()
                if txt:
                    blocks.append(txt)
            elif name in ("ul", "ol"):
                md_list = _convert_list(child)
                if md_list:
                    blocks.append(md_list)
            elif name == "blockquote":
                inner_md = html_fragment_to_markdown(child, base_url)
                if inner_md:
                    quoted = "\n".join(f"> {ln}" if ln.strip() else ">" for ln in inner_md.splitlines())
                    blocks.append(quoted)
            elif name == "pre":
                code_el = child.find("code")
                lang = ""
                if code_el:
                    for c in code_el.get("class") or []:
                        if c.startswith("language-"):
                            lang = c.removeprefix("language-")
                            break
                    code_txt = code_el.get_text("", strip=False).strip("\n")
                else:
                    code_txt = child.get_text("", strip=False).strip("\n")
                if code_txt:
                    blocks.append(f"```{lang}\n{code_txt}\n```")
            elif name == "table":
                tbl = _convert_table(child)
                if tbl:
                    blocks.append(tbl)
            elif name == "figure":
                img = child.find("img")
                if img and img.get("src"):
                    src = urljoin(base_url, img["src"].strip())
                    alt = re.sub(r"\s+", " ", (img.get("alt") or "").strip())
                    blocks.append(f"![{alt}]({src})")
                cap = child.find("figcaption")
                if cap:
                    cap_txt = _clean_inline_ws(_html_inline_to_markdown(cap, base_url)).strip()
                    if cap_txt:
                        blocks.append(f"*{cap_txt}*")
            elif name == "img":
                src = (child.get("src") or "").strip()
                if src:
                    alt = re.sub(r"\s+", " ", (child.get("alt") or "").strip())
                    blocks.append(f"![{alt}]({urljoin(base_url, src)})")
            elif name == "hr":
                blocks.append("---")
            else:
                _walk(child)

    _walk(container)
    return re.sub(r"\n{3,}", "\n\n", "\n\n".join(b for b in blocks if b.strip())).strip()


def extract_rsc_joined_payload(html_text: str) -> str:
    """Concatenate Next.js RSC self.__next_f.push([1, "..."]) chunks into a single string."""
    chunks = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', html_text, re.S)
    parts: list[str] = []
    for ch in chunks:
        try:
            parts.append(json.loads(f'"{ch}"'))
        except Exception:
            continue
    return "".join(parts)


def sanity_portable_text_to_markdown(blocks: list[Any], base_url: str = CLAUDE_RESOURCES_URL) -> str:
    """Convert Sanity Portable Text block arrays (used in Claude Guides) into Markdown."""
    out_lines: list[str] = []
    list_counters: dict[int, int] = {}

    for blk in blocks or []:
        if not isinstance(blk, dict):
            continue
        btype = blk.get("_type")
        if btype == "block":
            mark_defs = {
                md.get("_key"): md
                for md in (blk.get("markDefs") or [])
                if isinstance(md, dict) and md.get("_key")
            }
            span_parts: list[str] = []
            for ch in blk.get("children") or []:
                if not isinstance(ch, dict):
                    continue
                txt = str(ch.get("text") or "")
                if not txt:
                    continue
                marks = ch.get("marks") or []
                for mk in marks:
                    if mk == "code":
                        txt = f"`{txt}`"
                    elif mk == "strong":
                        txt = f"**{txt}**"
                    elif mk == "em":
                        txt = f"*{txt}*"
                    elif mk in mark_defs:
                        mdef = mark_defs[mk]
                        href = mdef.get("href") or mdef.get("url") or ""
                        if href:
                            txt = f"[{txt}]({urljoin(base_url, str(href))})"
                span_parts.append(txt)
            line = re.sub(r"[ \t]+", " ", "".join(span_parts)).strip()
            if not line:
                continue

            style = str(blk.get("style") or "normal")
            list_item = blk.get("listItem")
            level = max(1, int(blk.get("level") or 1))
            if list_item:
                indent = "  " * (level - 1)
                if list_item == "number":
                    list_counters[level] = list_counters.get(level, 0) + 1
                    out_lines.append(f"{indent}{list_counters[level]}. {line}")
                else:
                    out_lines.append(f"{indent}- {line}")
            else:
                list_counters.clear()
                if style == "h1":
                    out_lines.append(f"\n## {line}\n")
                elif style == "h2":
                    out_lines.append(f"\n### {line}\n")
                elif style == "h3":
                    out_lines.append(f"\n#### {line}\n")
                elif style == "h4":
                    out_lines.append(f"\n##### {line}\n")
                elif style == "blockquote":
                    out_lines.append(f"\n> {line}\n")
                else:
                    out_lines.append(f"\n{line}\n")
        elif btype in ("callout", "tip", "note") and isinstance(blk.get("body"), list):
            inner = sanity_portable_text_to_markdown(blk["body"], base_url)
            if inner:
                quoted = "\n".join(f"> {ln}" if ln.strip() else ">" for ln in inner.splitlines())
                out_lines.append(f"\n{quoted}\n")
        elif btype == "code" and blk.get("code"):
            lang = str(blk.get("language") or "")
            out_lines.append(f"\n```{lang}\n{str(blk['code']).strip()}\n```\n")
        elif btype == "table" and isinstance(blk.get("rows"), list):
            rows = []
            for r in blk["rows"]:
                cells = [str(c).replace("|", "\\|").replace("\n", " ").strip() for c in (r.get("cells") or [])]
                if any(cells):
                    rows.append(cells)
            if rows:
                cols = max(len(r) for r in rows)
                norm = [r + [""] * (cols - len(r)) for r in rows]
                tbl_lines = [
                    "| " + " | ".join(norm[0]) + " |",
                    "| " + " | ".join(["---"] * cols) + " |",
                ] + ["| " + " | ".join(r) + " |" for r in norm[1:]]
                out_lines.append("\n" + "\n".join(tbl_lines) + "\n")

    return re.sub(r"\n{3,}", "\n\n", "\n".join(out_lines)).strip()


def _parse_embedded_human_date(text: str) -> str | None:
    m = re.search(
        r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},\s+20\d{2}\b",
        text or "",
    )
    if not m:
        return None
    return parse_human_date(m.group(0))


def discover_claude_resources_candidates(
    session: requests.Session,
    since_date: date | None,
    max_article_pages: int = 5,
) -> tuple[list[dict[str, Any]], set[str]]:
    """Discover Articles, Guides, and Webinars from https://claude.com/resources."""
    by_url: dict[str, dict[str, Any]] = {}
    ordered_urls: list[str] = []

    def _register(url: str, resource_type: str, title: str, hint_date: str | None) -> None:
        canon = normalize_url(url)
        if not canon:
            return
        if canon not in by_url:
            by_url[canon] = {
                "url": canon,
                "slug": extract_slug(canon),
                "resource_type": resource_type,
                "title": (title or "").strip(),
                "hint_date": hint_date,
            }
            ordered_urls.append(canon)
        else:
            existing = by_url[canon]
            if not existing["hint_date"] and hint_date:
                existing["hint_date"] = hint_date
            if not existing["title"] and title:
                existing["title"] = title.strip()

    # 1. Articles: HTML index (captures same-day items ahead of cached RSS) + RSS feed
    for page in range(1, max_article_pages + 1):
        page_url = CLAUDE_RESOURCES_ARTICLES_URL if page == 1 else f"{CLAUDE_RESOURCES_ARTICLES_URL}?page={page}"
        try:
            resp = session.get(page_url, timeout=30)
            if resp.status_code == 404:
                break
            resp.raise_for_status()
        except Exception as exc:
            print(f"  [WARN] Failed to fetch {page_url}: {exc}", file=sys.stderr)
            break
        soup = BeautifulSoup(resp.text, "html.parser")
        main_el = soup.find("main") or soup
        page_dates: list[date] = []
        found_on_page = 0
        for a in main_el.find_all("a", href=True):
            href = (a.get("href") or "").strip()
            if not href.startswith("/resources/articles/"):
                continue
            full_url = normalize_url(urljoin(CLAUDE_RESOURCES_URL, href))
            if urlparse(full_url).path.count("/") != 3:
                continue
            card_text = a.get_text(" ", strip=True)
            hint_d = _parse_embedded_human_date(card_text)
            if hint_d:
                try:
                    page_dates.append(date.fromisoformat(hint_d))
                except ValueError:
                    pass
            h_el = a.find(["h2", "h3", "h4"])
            title = h_el.get_text(" ", strip=True) if h_el else ""
            _register(full_url, "article", title, hint_d)
            found_on_page += 1

        if since_date is None or found_on_page == 0:
            break
        # Check the last grid ("All articles") dates to decide whether to continue paginating
        grids = main_el.select('[class*="ResourcesIndex"][class*="grid"]')
        all_grid = grids[-1] if grids else main_el
        all_grid_dates: list[date] = []
        for a in all_grid.find_all("a", href=True):
            if (a.get("href") or "").startswith("/resources/articles/"):
                hd = _parse_embedded_human_date(a.get_text(" ", strip=True))
                if hd:
                    try:
                        all_grid_dates.append(date.fromisoformat(hd))
                    except ValueError:
                        pass
        if all_grid_dates and min(all_grid_dates) < since_date:
            break
        if not soup.select_one(f'a[href*="page={page + 1}"]'):
            break

    try:
        rss_resp = session.get(CLAUDE_RESOURCES_ARTICLES_RSS_URL, timeout=30)
        rss_resp.raise_for_status()
        art_feed = feedparser.parse(rss_resp.content)
        for entry in art_feed.entries:
            link = normalize_url(entry.get("link") or entry.get("id") or "")
            if "/resources/articles/" not in link:
                continue
            _register(link, "article", entry.get("title") or "", parse_rss_date(entry))
    except Exception as exc:
        print(f"  [WARN] Failed to fetch {CLAUDE_RESOURCES_ARTICLES_RSS_URL}: {exc}", file=sys.stderr)

    # 2. Webinars: RSS feed (accurate publish dates) + page 1 HTML index
    try:
        wrss_resp = session.get(CLAUDE_RESOURCES_WEBINARS_RSS_URL, timeout=30)
        wrss_resp.raise_for_status()
        web_feed = feedparser.parse(wrss_resp.content)
        for entry in web_feed.entries:
            link = normalize_url(entry.get("link") or entry.get("id") or "")
            if "/resources/webinars/" not in link or urlparse(link).netloc != "claude.com":
                continue
            _register(link, "webinar", entry.get("title") or "", parse_rss_date(entry))
    except Exception as exc:
        print(f"  [WARN] Failed to fetch {CLAUDE_RESOURCES_WEBINARS_RSS_URL}: {exc}", file=sys.stderr)

    try:
        whtml_resp = session.get(CLAUDE_RESOURCES_WEBINARS_URL, timeout=30)
        whtml_resp.raise_for_status()
        wsoup = BeautifulSoup(whtml_resp.text, "html.parser")
        wmain = wsoup.find("main") or wsoup
        for a in wmain.find_all("a", href=True):
            href = (a.get("href") or "").strip()
            if not (href.startswith("/resources/webinars/") or href.startswith("https://claude.com/resources/webinars/")):
                continue
            full_url = normalize_url(urljoin(CLAUDE_RESOURCES_URL, href))
            if urlparse(full_url).path.count("/") != 3 or full_url.endswith(".xml"):
                continue
            h_el = a.find(["h2", "h3", "h4"])
            title = h_el.get_text(" ", strip=True) if h_el else ""
            # Only set hint_date from HTML if not already known from RSS (HTML shows future event dates)
            _register(full_url, "webinar", title, None)
    except Exception as exc:
        print(f"  [WARN] Failed to fetch {CLAUDE_RESOURCES_WEBINARS_URL}: {exc}", file=sys.stderr)

    # 3. Guides: paginated /resources/guides (top-level guide cover URLs only)
    for page in range(1, 5):
        g_url = CLAUDE_RESOURCES_GUIDES_URL if page == 1 else f"{CLAUDE_RESOURCES_GUIDES_URL}?page={page}"
        try:
            gresp = session.get(g_url, timeout=30)
            if gresp.status_code == 404:
                break
            gresp.raise_for_status()
        except Exception as exc:
            print(f"  [WARN] Failed to fetch {g_url}: {exc}", file=sys.stderr)
            break
        gsoup = BeautifulSoup(gresp.text, "html.parser")
        gmain = gsoup.find("main") or gsoup
        found_guides = 0
        for a in gmain.find_all("a", href=True):
            href = (a.get("href") or "").strip()
            if not href.startswith("/resources/guides/"):
                continue
            full_url = normalize_url(urljoin(CLAUDE_RESOURCES_URL, href))
            if urlparse(full_url).path.count("/") != 3:
                continue
            h_el = a.find(["h2", "h3", "h4"])
            title = h_el.get_text(" ", strip=True) if h_el else ""
            _register(full_url, "guide", title, None)
            found_guides += 1
        if found_guides == 0 or not gsoup.select_one(f'a[href*="page={page + 1}"]'):
            break

    candidates = [by_url[u] for u in ordered_urls]
    return candidates, set(by_url.keys())


def fetch_claude_resource_detail(
    session: requests.Session,
    candidate: dict[str, Any],
    today_str: str,
) -> dict[str, Any]:
    """Fetch and parse a single Claude Resources article, guide, or webinar page."""
    url = candidate["url"]
    slug = candidate["slug"]
    rtype = candidate["resource_type"]
    resp = session.get(url, timeout=30)
    resp.raise_for_status()
    raw_html = resp.text
    soup = BeautifulSoup(raw_html, "html.parser")
    main = soup.find("main") or soup

    h1 = main.find("h1")
    title = (h1.get_text(" ", strip=True) if h1 else "") or candidate.get("title") or slug
    meta_desc_el = soup.find("meta", attrs={"name": "description"}) or soup.find("meta", attrs={"property": "og:description"})
    lead = (meta_desc_el.get("content") or "").strip() if meta_desc_el else ""

    author = ""
    category = ""
    products: list[str] = []
    pub_date = candidate.get("hint_date")
    reading_time = ""
    event_schedule = ""
    body_md = ""

    # Parse JSON-LD BlogPosting / Article if present
    for sc in soup.find_all("script", type="application/ld+json"):
        try:
            ld = json.loads(sc.get_text() or "{}")
        except Exception:
            continue
        if isinstance(ld, dict) and ld.get("@type") in ("BlogPosting", "Article", "NewsArticle"):
            if ld.get("headline"):
                title = str(ld["headline"]).strip()
            if ld.get("description") and not lead:
                lead = str(ld["description"]).strip()
            if ld.get("datePublished"):
                dp = str(ld["datePublished"]).strip()[:10]
                if re.match(r"^\d{4}-\d{2}-\d{2}$", dp):
                    pub_date = dp
            raw_auth = ld.get("author")
            if isinstance(raw_auth, list):
                names = [str(a.get("name", "")).strip() for a in raw_auth if isinstance(a, dict) and a.get("name")]
                author = ", ".join(names)
            elif isinstance(raw_auth, dict) and raw_auth.get("name"):
                author = str(raw_auth["name"]).strip()

    if rtype == "article":
        # Extract DetailHero metadata (Category, Product, Author, Date, Reading time)
        hero = main.select_one('[class*="DetailHero"]')
        if hero:
            sub = hero.select_one('[class*="subheading"]')
            if sub and sub.get_text(" ", strip=True):
                lead = sub.get_text(" ", strip=True)
            hero_pairs = hero.select("dl > div, [class*='metaItem'], [class*='metaRow']")
            for pair in hero_pairs:
                txt = pair.get_text(" | ", strip=True)
                if " | " in txt:
                    k, v = txt.split(" | ", 1)
                    kl = k.strip().lower()
                    if kl == "category" and not category:
                        category = v.strip()
                    elif kl == "product":
                        products.extend([p.strip() for p in v.split(",") if p.strip()])
                    elif kl == "author" and not author:
                        author = v.strip()
                    elif kl == "date" and not pub_date:
                        pub_date = parse_human_date(v.strip()) or pub_date
                    elif kl == "reading time":
                        reading_time = v.strip()
            if not category:
                cat_link = hero.select_one('a[href^="/resources/"]')
                if cat_link and cat_link.get_text(strip=True):
                    category = cat_link.get_text(" ", strip=True)

        if not pub_date:
            meta_pub = soup.find("meta", attrs={"property": "article:published_time"})
            if meta_pub and meta_pub.get("content"):
                m_d = re.match(r"^(\d{4}-\d{2}-\d{2})", meta_pub["content"].strip())
                if m_d:
                    pub_date = m_d.group(1)

        content_el = (
            main.select_one('[class*="ArticleLayout"][class*="content"]')
            or main.select_one(".text-rich-text--article")
            or main.find("article")
            or main
        )
        body_md = html_fragment_to_markdown(content_el, url)
        category = category or "Articles"

    elif rtype == "guide":
        category = "Guide"
        joined_rsc = extract_rsc_joined_payload(raw_html)
        m_pub = re.search(r'"publishedDate":"(\d{4}-\d{2}-\d{2})"', joined_rsc)
        if m_pub:
            pub_date = m_pub.group(1)
        chapters: list[dict[str, Any]] = []
        ch_idx = joined_rsc.find('"chapters":[')
        if ch_idx != -1:
            try:
                chapters, _ = json.JSONDecoder().raw_decode(joined_rsc, ch_idx + len('"chapters":'))
            except Exception:
                chapters = []

        md_sections: list[str] = []
        cover_desc = main.select_one('[class*="coverDescription"]')
        if cover_desc:
            cover_md = html_fragment_to_markdown(cover_desc, url)
            if cover_md:
                md_sections.append(cover_md)
        if chapters:
            toc_lines = ["## 章節目錄"]
            for i, ch in enumerate(chapters, 1):
                ctitle = str(ch.get("title") or f"Chapter {i}").strip()
                rt = ch.get("readTime")
                suffix = f"（約 {rt} 分鐘）" if rt else ""
                toc_lines.append(f"{i}. {ctitle}{suffix}")
            md_sections.append("\n".join(toc_lines))
            for i, ch in enumerate(chapters, 1):
                ctitle = str(ch.get("title") or f"Chapter {i}").strip()
                cbody = sanity_portable_text_to_markdown(ch.get("body") or [], url)
                if cbody:
                    md_sections.append(f"## Chapter {i:02d}: {ctitle}\n\n{cbody}")
        body_md = "\n\n".join(s for s in md_sections if s.strip()).strip()
        if not body_md:
            body_md = html_fragment_to_markdown(main, url)

    elif rtype == "webinar":
        category = "Webinar"
        hero_copy = main.select_one('[class*="WebinarPage"][class*="heroCopy"]') or main.select_one('[class*="Hero"]')
        if hero_copy:
            first_line = hero_copy.get_text("\n", strip=True).splitlines()[0] if hero_copy.get_text(strip=True) else ""
            if first_line and first_line != title:
                event_schedule = first_line
        desc_el = main.select_one('[class*="WebinarPage"][class*="description"]')
        split_els = main.select('[class*="WebinarPage"][class*="split"]')

        webinar_sections: list[str] = []
        if desc_el:
            desc_md = html_fragment_to_markdown(desc_el, url)
            if desc_md:
                webinar_sections.append(f"## 研討會簡介\n\n{desc_md}")
                if not lead:
                    lead = desc_el.get_text(" ", strip=True)[:280]
        if split_els:
            for split_el in split_els:
                sec_md = html_fragment_to_markdown(split_el, url)
                if sec_md:
                    webinar_sections.append(sec_md)
        else:
            learn_el = main.select_one('[class*="learnBody"]')
            if learn_el:
                learn_md = html_fragment_to_markdown(learn_el, url)
                if learn_md:
                    webinar_sections.append(learn_md)
        body_md = "\n\n".join(webinar_sections).strip()
        if not body_md:
            body_md = lead or title

    final_date = pub_date or today_str

    header_lines = [f"# {title}", ""]
    if lead:
        header_lines.extend([lead, ""])
    meta_bullets = [f"- 類型：{category}"]
    if author:
        meta_bullets.append(f"- 作者：{author}")
    if products:
        meta_bullets.append(f"- 相關產品：{', '.join(dict.fromkeys(products))}")
    if event_schedule:
        meta_bullets.append(f"- 活動時間／狀態：{event_schedule}")
    if reading_time:
        meta_bullets.append(f"- 閱讀時間：{reading_time}")
    meta_bullets.append(f"- 發布日期：{final_date}")
    meta_bullets.append(f"- 原文網址：<{url}>")
    header_lines.extend(meta_bullets)
    header_lines.extend(["", "---", ""])
    raw_markdown = "\n".join(header_lines) + (body_md or lead or title)

    req_tags = ["Claude 官方資源"]
    if category and category not in req_tags:
        req_tags.append(category)
    for prod in products:
        if prod and prod not in req_tags:
            req_tags.append(prod)

    meta_dict: dict[str, list[str]] = {
        "Source": ["claude.com/resources"],
        "Category": [category],
    }
    if products:
        meta_dict["Product"] = list(dict.fromkeys(products))
    if author:
        meta_dict["Author"] = [author]
    if event_schedule:
        meta_dict["Schedule"] = [event_schedule]

    force_status = "教學指南" if rtype in ("guide", "webinar") else None
    default_status = "教學指南" if (rtype in ("guide", "webinar") or category in ("Best practices", "Perspectives", "Insights")) else "整合上線"

    return {
        "id": f"claude-resources-{rtype}-{slug}",
        "slug": f"res-{rtype}-{slug}",
        "resource_type": rtype,
        "source": SOURCE_CLAUDE_RESOURCES,
        "url": url,
        "guid": url,
        "date": final_date,
        "title": title,
        "lead": lead,
        "author": author,
        "category": category,
        "meta": meta_dict,
        "body": raw_markdown[:28000],
        "raw_markdown": raw_markdown,
        "required_tags": req_tags,
        "default_status": default_status,
        "force_status": force_status,
    }


def fetch_claude_resources_details(
    session: requests.Session,
    existing_keys: set[str],
    existing_ids: set[str],
    known_resources_urls: set[str] | None,
    effective_floor: date | None,
    limit: int = DEFAULT_CLAUDE_RESOURCES_LIMIT,
    backfill: bool = False,
    delay: float = 0.25,
) -> tuple[list[dict[str, Any]], set[str]]:
    """Fetch Articles, Guides, and Webinars from https://claude.com/resources via full-set URL diffing."""
    scan_since = effective_floor if (known_resources_urls is None or backfill) else None
    candidates, all_current_urls = discover_claude_resources_candidates(
        session,
        since_date=scan_since,
        max_article_pages=6 if scan_since else 1,
    )

    today_str = datetime.now(TAIPEI_TZ).strftime("%Y-%m-%d")
    selected_candidates: list[dict[str, Any]] = []

    if backfill:
        for cand in candidates:
            item_id = f"claude-resources-{cand['resource_type']}-{cand['slug']}"
            if cand["url"] in existing_keys or item_id in existing_ids:
                continue
            if effective_floor and cand["hint_date"]:
                try:
                    if date.fromisoformat(cand["hint_date"]) < effective_floor:
                        continue
                except ValueError:
                    pass
            selected_candidates.append(cand)
            if len(selected_candidates) >= limit:
                break
        updated_known = (known_resources_urls or set()) | all_current_urls
    elif known_resources_urls is None:
        # Initial baseline: record all discovered URLs and ingest items on/after effective_floor
        for cand in candidates:
            item_id = f"claude-resources-{cand['resource_type']}-{cand['slug']}"
            if cand["url"] in existing_keys or item_id in existing_ids:
                continue
            if effective_floor and cand["hint_date"]:
                try:
                    if date.fromisoformat(cand["hint_date"]) < effective_floor:
                        continue
                except ValueError:
                    pass
            # Skip webinars without RSS date on initial seed (old/recurring ones not in recent RSS)
            if cand["resource_type"] == "webinar" and not cand["hint_date"] and effective_floor:
                continue
            selected_candidates.append(cand)
        updated_known = set(all_current_urls)
    else:
        # Order-independent full-set diff: ingest EVERY newly discovered URL
        for cand in candidates:
            item_id = f"claude-resources-{cand['resource_type']}-{cand['slug']}"
            if cand["url"] in known_resources_urls or cand["url"] in existing_keys or item_id in existing_ids:
                continue
            selected_candidates.append(cand)
        updated_known = known_resources_urls | all_current_urls

    new_details: list[dict[str, Any]] = []
    for idx, cand in enumerate(selected_candidates):
        if idx > 0 and delay > 0:
            time.sleep(delay)
        try:
            detail = fetch_claude_resource_detail(session, cand, today_str)
        except Exception as exc:
            print(f"  [WARN] Failed to fetch Claude resource {cand['url']}: {exc}", file=sys.stderr)
            continue

        # On initial baseline or backfill, enforce effective_floor against actual detail date
        if (known_resources_urls is None or backfill) and effective_floor:
            try:
                if date.fromisoformat(detail["date"]) < effective_floor:
                    continue
            except ValueError:
                pass
        new_details.append(detail)

    return new_details, updated_known


def fetch_detail_page(session: requests.Session, candidate: CandidateEntry) -> dict[str, Any]:
    """Fetch and parse a single changelog detail page."""
    resp = session.get(candidate.url, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    main = soup.find("main") or soup

    # Official display date
    kicker = main.select_one('[class*="postKicker"] span') or main.select_one('[class*="postDate"]')
    display_date = parse_human_date(kicker.get_text(" ", strip=True) if kicker else "")
    final_date = display_date or candidate.hint_date or datetime.now(TAIPEI_TZ).strftime("%Y-%m-%d")

    # Title & lead
    h1 = main.select_one('h1[class*="postTitle"]') or main.find("h1")
    title = h1.get_text(" ", strip=True) if h1 else candidate.title

    lead_el = main.select_one('[class*="postLead"]')
    lead = lead_el.get_text(" ", strip=True) if lead_el else ""

    # Structured metadata (Product, Feature, Account type, Stage, Related links)
    meta: dict[str, list[str]] = {}
    meta_dl = main.select_one('dl[class*="meta"]')
    if meta_dl:
        for group in meta_dl.find_all("div", recursive=False):
            dt = group.find("dt")
            dd = group.find("dd")
            if not dt or not dd:
                continue
            key = dt.get_text(" ", strip=True)
            if key.lower() == "share":
                continue
            links = dd.find_all("a")
            if links:
                if key.lower() == "related links":
                    vals = [
                        f"{a.get_text(' ', strip=True)} ({a.get('href', '')})"
                        for a in links
                        if a.get_text(" ", strip=True)
                    ]
                else:
                    vals = [a.get_text(" ", strip=True) for a in links if a.get_text(" ", strip=True)]
            else:
                text_val = dd.get_text(" ", strip=True)
                vals = [text_val] if text_val else []
            if vals:
                meta[key] = vals

    # Full article body (excluding the 'Earlier updates' section)
    entry_article = main.select_one('article[class*="entry"]')
    body_paragraphs: list[str] = []
    if entry_article:
        for el in entry_article.find_all(["h2", "h3", "h4", "p", "li", "pre"]):
            txt = el.get_text(" ", strip=True)
            if txt:
                if el.name == "li":
                    body_paragraphs.append(f"- {txt}")
                else:
                    body_paragraphs.append(txt)
    body_text = "\n\n".join(body_paragraphs)
    if not body_text:
        body_text = lead

    return {
        "source": SOURCE_CLAUDE_CHANGELOG,
        "url": candidate.url,
        "guid": candidate.guid,
        "date": final_date,
        "title": title,
        "lead": lead,
        "meta": meta,
        "body": body_text,
    }


def load_dotenv_file(env_path: Path) -> None:
    """Load simple KEY=VALUE lines from .env without overriding existing environment variables."""
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        if key and key not in os.environ:
            os.environ[key] = val


def find_claude_cli() -> str | None:
    """Locate the local Claude Code CLI executable."""
    explicit = os.getenv("CLAUDE_CLI_PATH", "").strip()
    if explicit and Path(explicit).is_file():
        return explicit
    which_path = shutil.which("claude")
    if which_path:
        return which_path
    fallback = Path.home() / ".local" / "bin" / "claude"
    if fallback.is_file():
        return str(fallback)
    return None


def build_summary_record(detail: dict[str, Any], result: dict[str, Any]) -> dict[str, Any]:
    status = result.get("status", detail.get("default_status", "整合上線"))
    if detail.get("force_status"):
        status = detail["force_status"]
    elif detail.get("source") == SOURCE_CLAUDE_DEV_BLOG and detail.get("default_status") == "教學指南":
        status = "教學指南"
    if status not in VALID_STATUSES:
        status = "整合上線"
    raw_tags = [str(t).strip() for t in result.get("tags", []) if str(t).strip()]
    tags: list[str] = []
    seen_lower: set[str] = set()
    for t in list(detail.get("required_tags", [])) + raw_tags:
        low = t.lower()
        if t and low not in seen_lower:
            seen_lower.add(low)
            tags.append(t)
    if not tags:
        tags = ["Claude"]
    record: dict[str, Any] = {
        "id": detail.get("id") or f"{detail['date']}-{extract_slug(detail['url'])}",
        "source": detail.get("source") or SOURCE_CLAUDE_CHANGELOG,
        "date": detail["date"],
        "title": detail["title"],
        "status": status,
        "tags": tags[:6],
        "summary": str(result.get("summary", "")).strip(),
        "mechanism": str(result.get("mechanism", "")).strip(),
        "plans": str(result.get("plans", "")).strip(),
        "setup": str(result.get("setup", "")).strip(),
        "url": detail["url"],
    }
    for extra_key in ("author", "category", "diagram", "translation_path"):
        if detail.get(extra_key):
            record[extra_key] = detail[extra_key]
    return record


def run_llm_text(
    backend: str,
    cli_path: str | None,
    api_client: Any,
    model: str,
    prompt: str,
    system_prompt: str = "",
    timeout: int = 360,
    max_tokens: int = 16000,
) -> str:
    """Invoke either local Claude CLI or Anthropic API for free-form Markdown / SVG generation."""
    last_err: Exception | None = None
    for attempt in range(1, 4):
        try:
            if backend == "claude-cli":
                if not cli_path:
                    raise RuntimeError("claude CLI not found")
                combined = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt
                env = os.environ.copy()
                env.pop("ANTHROPIC_API_KEY", None)
                proc = subprocess.run(
                    [
                        cli_path,
                        "-p",
                        "--output-format",
                        "text",
                        "--no-session-persistence",
                        "--tools",
                        "",
                        "--model",
                        model,
                    ],
                    input=combined,
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                    env=env,
                )
                if proc.returncode != 0:
                    raise RuntimeError(
                        f"claude CLI exited {proc.returncode}: {(proc.stderr or proc.stdout).strip()[:400]}"
                    )
                text = proc.stdout.strip()
                if not text:
                    raise RuntimeError("claude CLI returned empty text output.")
                return text
            else:
                response = api_client.messages.create(
                    model=model,
                    max_tokens=max_tokens,
                    temperature=0.2,
                    system=system_prompt or SYSTEM_PROMPT,
                    messages=[{"role": "user", "content": prompt}],
                )
                parts = [
                    getattr(b, "text", "")
                    for b in response.content
                    if getattr(b, "type", None) == "text"
                ]
                text = "\n".join(p for p in parts if p).strip()
                if not text:
                    raise RuntimeError("Anthropic API returned empty text output.")
                return text
        except Exception as exc:
            last_err = exc
            if attempt < 3:
                wait = 4 * attempt
                print(f"    [WARN] LLM text attempt {attempt} failed ({exc}); retrying in {wait}s...", file=sys.stderr)
                time.sleep(wait)
    raise RuntimeError(f"LLM text generation failed after 3 attempts: {last_err}")


def localize_guide_media(
    session: requests.Session,
    md_text: str,
    media_dir: Path,
) -> str:
    """Download embedded claude.dev/media/* images locally to bypass CORP same-origin blocking."""
    img_pattern = re.compile(r"(!\[[^\]]*\]\()(https://claude\.dev/media/([^)\s]+\.(?:png|jpe?g|webp|gif|svg)))(\))", re.I)
    matches = list(img_pattern.finditer(md_text))
    if not matches:
        return md_text

    media_dir.mkdir(parents=True, exist_ok=True)
    downloaded_map: dict[str, str] = {}
    for m in matches:
        full_url = m.group(2)
        filename = re.sub(r"[^a-zA-Z0-9._-]+", "_", m.group(3))
        if full_url in downloaded_map:
            continue
        target = media_dir / filename
        if not target.exists() or target.stat().st_size == 0:
            try:
                resp = session.get(full_url, timeout=30)
                resp.raise_for_status()
                target.write_bytes(resp.content)
            except Exception as exc:
                print(f"    [WARN] Failed to mirror guide image {full_url}: {exc}", file=sys.stderr)
                continue
        downloaded_map[full_url] = f"./assets/media/{filename}"

    def _replace(match: re.Match[str]) -> str:
        local_rel = downloaded_map.get(match.group(2))
        if not local_rel:
            return match.group(0)
        return f"{match.group(1)}{local_rel}{match.group(4)}"

    return img_pattern.sub(_replace, md_text)


CLAUDE_DEV_INLINE_SVG_STYLE = """
:root, svg {
  --bg: #faf9f5;
  --bg-raised: #f1efe8;
  --bg-panel: #ece9e0;
  --ink: #141413;
  --ink-2: #4c4b45;
  --ink-3: #7b7a72;
  --ink-4: #a8a69d;
  --accent: #c15f3c;
  --accent-deep: #a94e2f;
  --paper: #141413;
  --paper-2: #2a2927;
  --line: #14141338;
  --line-soft: #1414131c;
  --panel: #f2f0ea;
  --panel-2: #edeae2;
  --fig-focal: #c15f3c;
  --fig-mark: 1px;
  --fig-num-variant: tabular-nums;
  --viz-muted: #65645e;
  --viz-wash: #f1efe8;
  --viz-wash-2: #ece9e0;
  --viz-b0: #788c5d;
  --viz-b1: #b57da8;
  --viz-b2: #955488;
  --viz-b3: #763269;
  --viz-b4: #501a47;
  --viz-b5: #728eb7;
  --viz-b6: #4f70a0;
  --viz-b7: #31507e;
  --viz-b8: #183053;
  --viz-b9: #8e8c87;
  --viz-m1: #3d3d3a;
  --viz-g0: #b46d4f;
  --viz-g1: #7a7973;
  --viz-g2: #86847e;
  --viz-g3: #9a9892;
  --fig-series-1: #3d3d3a;
  --fig-series-2: #65645e;
  --fig-series-3: #8e8c87;
  --fig-dash-1: none;
  --fig-dash-2: 5 3;
  --fig-dash-3: 1.5 3;
  --fig-chart-ink: #65645e;
  --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans TC", "PingFang TC", sans-serif;
  --mono: ui-monospace, "SF Mono", Menlo, Monaco, Consolas, monospace;
}
.viz-t-ink { fill: var(--ink); }
.viz-t-body { fill: var(--ink-2); }
.viz-t-muted { fill: var(--fig-chart-ink); }
.viz-num { font-variant-numeric: tabular-nums; }
.viz-rule { stroke: var(--line); stroke-width: 1px; }
.viz-grid { stroke: var(--line-soft); stroke-width: 1px; }
.viz-sq.b0 { fill: var(--viz-b0); }
.viz-sq.b1 { fill: var(--viz-b1); }
.viz-sq.b2 { fill: var(--viz-b2); }
.viz-sq.b3 { fill: var(--viz-b3); }
.viz-sq.b4 { fill: var(--viz-b4); }
.viz-sq.b5 { fill: var(--viz-b5); }
.viz-sq.b6 { fill: var(--viz-b6); }
.viz-sq.b7 { fill: var(--viz-b7); }
.viz-sq.b8 { fill: var(--viz-b8); }
.viz-sq.b9 { fill: var(--viz-b9); }
.viz-sq.bx { fill: transparent; }
.viz-hl { fill: none; stroke: var(--ink); stroke-width: 1px; }
.viz-focus { fill: none; opacity: 0; }
.m0 { --c: var(--fig-focal); }
.m1 { --c: var(--fig-series-1); --dash: var(--fig-dash-1); }
.m2 { --c: var(--fig-series-2); --dash: var(--fig-dash-2); }
.m3 { --c: var(--fig-series-3); --dash: var(--fig-dash-3); }
.ghost.m0 { --c: var(--viz-g0); }
.ghost.m1 { --c: var(--viz-g1); }
.ghost.m2 { --c: var(--viz-g2); }
.ghost.m3 { --c: var(--viz-g3); }
.viz-ring { fill: none; stroke: var(--c); stroke-width: var(--fig-mark); }
.viz-dot { fill: var(--c); }
.viz-bg, .viz-row { --under: var(--bg); }
.viz-bg.band, .viz-row.band, .viz-bg.hot, .viz-row.hot { --under: var(--viz-wash); }
.viz-bg.band.hot, .viz-row.band.hot { --under: var(--viz-wash-2); }
.viz-bg { fill: var(--under); }
.viz-mk line { stroke: var(--c); stroke-width: var(--fig-mark); stroke-dasharray: var(--dash, none); }
.viz-mk .lo { fill: var(--under); stroke: var(--c); stroke-width: var(--fig-mark); }
.viz-mk .hi { fill: var(--c); }
.viz-halo { stroke: var(--under); stroke-width: 4px; stroke-linejoin: round; paint-order: stroke; }
.viz-key-ring { fill: var(--bg); stroke: var(--viz-muted); stroke-width: var(--fig-mark); }
.viz-key-dot { fill: var(--viz-muted); }
""".strip()


def wrap_standalone_claude_dev_svg(raw_svg: str, pad: float = 16.0) -> str:
    """Turn an inline claude.dev <svg> into a self-contained light-theme SVG file."""
    m = re.match(r"(<svg\b[^>]*>)(.*)(</svg>)", raw_svg.strip(), re.S)
    if not m:
        raise ValueError("Invalid inline <svg> block")
    open_tag, inner, close_tag = m.group(1), m.group(2), m.group(3)
    if "xmlns=" not in open_tag:
        open_tag = open_tag[:-1] + ' xmlns="http://www.w3.org/2000/svg">'

    bg_rect = ""
    vb_match = re.search(r'viewBox="([^"]+)"', open_tag)
    if vb_match:
        parts = [float(x) for x in re.split(r"[\s,]+", vb_match.group(1).strip())]
        if len(parts) == 4:
            vx, vy, vw, vh = parts
            nx, ny, nw, nh = vx - pad, vy - pad, vw + 2 * pad, vh + 2 * pad
            fmt = lambda n: f"{n:g}"
            new_vb = f"{fmt(nx)} {fmt(ny)} {fmt(nw)} {fmt(nh)}"
            open_tag = re.sub(r'viewBox="[^"]+"', f'viewBox="{new_vb}"', open_tag, count=1)
            if re.search(r'\bwidth="[^"]+"', open_tag):
                open_tag = re.sub(r'\bwidth="[^"]+"', f'width="{fmt(nw)}"', open_tag, count=1)
            else:
                open_tag = open_tag[:-1] + f' width="{fmt(nw)}">'
            if re.search(r'\bheight="[^"]+"', open_tag):
                open_tag = re.sub(r'\bheight="[^"]+"', f'height="{fmt(nh)}"', open_tag, count=1)
            else:
                open_tag = open_tag[:-1] + f' height="{fmt(nh)}">'
            bg_rect = (
                f'<rect x="{fmt(nx)}" y="{fmt(ny)}" '
                f'width="{fmt(nw)}" height="{fmt(nh)}" fill="#faf9f5"/>'
            )

    style_block = f"<style><![CDATA[\n{CLAUDE_DEV_INLINE_SVG_STYLE}\n]]></style>"
    out = f'<?xml version="1.0" encoding="UTF-8"?>\n{open_tag}\n{style_block}\n{bg_rect}\n{inner}\n{close_tag}\n'
    ET.fromstring(out)
    return out


def embed_claude_dev_inline_svgs(
    session: requests.Session,
    article_url: str,
    slug: str,
    md_text: str,
    media_dir: Path,
) -> str:
    """Extract inline SVG diagrams from claude.dev HTML and embed them above text-only diagram placeholders."""
    try:
        resp = session.get(article_url, timeout=30)
        resp.raise_for_status()
        html = resp.content.decode("utf-8", errors="replace")
    except Exception as exc:
        print(f"    [WARN] Could not fetch HTML for inline SVG extraction ({article_url}): {exc}", file=sys.stderr)
        return md_text

    art_m = re.search(r"<article\b[^>]*>.*</article>", html, re.S)
    scope = art_m.group(0) if art_m else html
    extracted: list[tuple[str, str, str]] = []  # (kind, rel_path, svg_id)

    media_dir.mkdir(parents=True, exist_ok=True)
    fig_idx = 0
    for fig_m in re.finditer(r"<figure\b[^>]*>(.*?)</figure>", scope, re.S):
        fig_html = fig_m.group(1)
        if re.search(r"<img\b", fig_html):
            continue
        svgs = re.findall(r"<svg\b[^>]*>.*?</svg>", fig_html, re.S)
        if not svgs:
            continue
        chosen = None
        kind = ""
        for s in svgs:
            tag = s[: s.find(">") + 1]
            if "art-diagram-wide" in tag:
                chosen = s
                kind = "art-diagram-wide"
                break
        if chosen is None:
            for s in svgs:
                tag = s[: s.find(">") + 1]
                if "viz-svg" in tag:
                    chosen = s
                    kind = "viz-svg"
                    break
        if chosen is None:
            continue

        fig_idx += 1
        tag = chosen[: chosen.find(">") + 1]
        id_m = re.search(r'\bid="([^"]+)"', tag)
        svg_id = id_m.group(1) if id_m else ""
        suffix = re.sub(r"[^a-z0-9-]+", "-", svg_id.lower()).strip("-") or f"fig-{fig_idx}"
        fname = f"fig-{slug}-{fig_idx:02d}-{suffix}.svg"
        target = media_dir / fname
        try:
            standalone = wrap_standalone_claude_dev_svg(chosen)
            target.write_text(standalone, encoding="utf-8")
            extracted.append((kind, f"./assets/media/{fname}", svg_id))
        except Exception as exc:
            print(f"    [WARN] Failed to serialize inline SVG #{fig_idx} for {slug}: {exc}", file=sys.stderr)

    if not extracted:
        return md_text

    def _clean_alt(line: str) -> str:
        s = re.sub(r"[*`\[\]]+", "", line.split("* 請到該頁面探索")[0]).strip()
        s = re.sub(r"^(?:圖|Diagram|示意圖|互動式圖表)[：:]\s*", "", s)
        return (s[:117] + "…") if len(s) > 120 else (s or "原文圖表")

    lines = md_text.splitlines()
    static_figs = [rel for kind, rel, _ in extracted if kind == "art-diagram-wide"]
    viz_figs = [rel for kind, rel, _ in extracted if kind == "viz-svg"]

    # Match art-diagram-wide SVGs to `*圖：...*` lines in order
    static_indices = [
        idx for idx, ln in enumerate(lines)
        if re.match(r"^\*(?:圖|Diagram|示意圖)[：:]", ln)
    ]
    insertions: list[tuple[int, str]] = []
    for idx, rel in zip(static_indices, static_figs):
        if rel not in md_text:
            insertions.append((idx, rel))

    # Match viz-svg figures to trailing `*互動式圖表：...*` lines if present
    if viz_figs:
        inter_indices = [
            idx for idx, ln in enumerate(lines)
            if re.match(r"^\*互動式圖表[：:]", ln)
        ]
        matched_inter = inter_indices[-len(viz_figs) :] if len(inter_indices) >= len(viz_figs) else inter_indices
        for idx, rel in zip(matched_inter, viz_figs):
            if rel not in md_text:
                insertions.append((idx, rel))

    for idx, rel in sorted(insertions, key=lambda t: t[0], reverse=True):
        alt = _clean_alt(lines[idx])
        lines.insert(idx, "")
        lines.insert(idx, f"![{alt}]({rel})")

    return "\n".join(lines) + ("\n" if md_text.endswith("\n") else "")


def _split_markdown_chunks(md_text: str, max_chars: int = 16000) -> list[str]:
    """Split very long Markdown (e.g. multi-chapter guides) on ## headings for faithful chunked translation."""
    if len(md_text) <= max_chars:
        return [md_text]
    sections = re.split(r"(?=\n##\s+)", md_text)
    chunks: list[str] = []
    current = ""
    for sec in sections:
        if current and len(current) + len(sec) > max_chars:
            chunks.append(current.strip())
            current = sec
        else:
            current += sec
    if current.strip():
        chunks.append(current.strip())
    return chunks or [md_text]


def translate_guide_markdown(
    backend: str,
    cli_path: str | None,
    api_client: Any,
    model: str,
    detail: dict[str, Any],
) -> str:
    """Translate a full Markdown article/guide/webinar faithfully into Traditional Chinese."""
    sys_prompt = (
        "你是一位專精 AI 工程與軟體開發的台灣繁體中文技術譯者。"
        "請將整篇英文技術文章『完整、逐段、忠實地』翻譯成流暢自然的台灣繁體中文 Markdown。\n"
        "嚴格規則：\n"
        "1. 不可省略、跳過或濃縮任何章節、段落、條列或案例；必須從頭到尾完整翻譯。\n"
        "2. 完整保留所有 Markdown 語法結構（# / ## / ### 標題、清單、引言、表格、連結網址、程式碼區塊與圖片連結 ![...](https://...)）。\n"
        "3. 圖片與影片的說明文字（alt text / caption）請翻成繁體中文，但 URL 保持原樣不可修改。\n"
        "4. 保留英文專有名詞、產品名稱、指令、模型名稱與程式碼原文（如 Claude Code、Agent Harness、CLAUDE.md、REVIEW.md、/ship、/eval-builder、Opus 5.5、Fable 5.2、Prompt Caching、Subagent 等）。\n"
        "5. 直接輸出翻譯後的完整 Markdown 本文，不要加任何開場白、結語或外層 ```markdown 圍欄。"
    )
    source_md = str(detail.get("raw_markdown") or detail.get("body") or "")
    chunks = _split_markdown_chunks(source_md, max_chars=16000)
    translated_parts: list[str] = []
    for c_idx, chunk in enumerate(chunks, 1):
        chunk_note = (
            f"（本篇為長文第 {c_idx}/{len(chunks)} 段，請維持語氣一致並直接銜接翻譯）\n\n"
            if len(chunks) > 1
            else ""
        )
        user_prompt = f"請完整翻譯以下文章為繁體中文 Markdown：{chunk_note}\n\n{chunk}"
        part = run_llm_text(
            backend=backend,
            cli_path=cli_path,
            api_client=api_client,
            model=model,
            prompt=user_prompt,
            system_prompt=sys_prompt,
            timeout=420,
            max_tokens=16000,
        )
        if part.startswith("```"):
            lines = part.splitlines()
            if len(lines) >= 2 and lines[-1].strip() == "```":
                part = "\n".join(lines[1:-1]).strip()
        translated_parts.append(part.strip())
    return "\n\n".join(p for p in translated_parts if p) + "\n"


def build_fallback_svg(title: str, summary: str, mechanism: str, setup: str) -> str:
    """Build a guaranteed-valid warm editorial fallback SVG if LLM SVG validation fails."""
    def wrap_cjk(text: str, width: int = 18, max_lines: int = 5) -> list[str]:
        clean = re.sub(r"\s+", " ", (text or "").strip())
        lines: list[str] = []
        cur = ""
        for ch in clean:
            cur += ch
            if len(cur) >= width:
                lines.append(cur)
                cur = ""
                if len(lines) >= max_lines:
                    break
        if cur and len(lines) < max_lines:
            lines.append(cur)
        return lines or ["（詳見摘要）"]

    def render_lines(lines: list[str], x: int, y_start: int, dy: int = 24) -> str:
        return "\n".join(
            f'<text x="{x}" y="{y_start + i * dy}" font-size="14" fill="#3D3934">{html.escape(ln)}</text>'
            for i, ln in enumerate(lines)
        )

    t = html.escape(title[:54])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 540" width="960" height="540" font-family="'Noto Sans TC','PingFang TC',-apple-system,sans-serif">
  <rect width="960" height="540" rx="20" fill="#FAF6F0"/>
  <rect x="28" y="24" width="904" height="74" rx="14" fill="#FFFFFF" stroke="#E6DFD3" stroke-width="1.5"/>
  <rect x="44" y="42" width="88" height="28" rx="14" fill="#FAEAE2"/>
  <text x="88" y="61" text-anchor="middle" font-size="13" font-weight="700" fill="#C96442">一張圖看懂</text>
  <text x="148" y="62" font-size="20" font-weight="700" fill="#1B1917">{t}</text>
  <rect x="28" y="122" width="286" height="386" rx="16" fill="#FFFFFF" stroke="#E6DFD3" stroke-width="1.5"/>
  <rect x="28" y="122" width="286" height="8" rx="4" fill="#C96442"/>
  <text x="48" y="164" font-size="16" font-weight="700" fill="#C96442">1. 核心問題與觀念</text>
  {render_lines(wrap_cjk(summary, 16, 10), 48, 200, 26)}
  <rect x="337" y="122" width="286" height="386" rx="16" fill="#FFFFFF" stroke="#E6DFD3" stroke-width="1.5"/>
  <rect x="337" y="122" width="286" height="8" rx="4" fill="#3730A3"/>
  <text x="357" y="164" font-size="16" font-weight="700" fill="#3730A3">2. 運作機制與架構</text>
  {render_lines(wrap_cjk(mechanism, 16, 10), 357, 200, 26)}
  <rect x="646" y="122" width="286" height="386" rx="16" fill="#FFFFFF" stroke="#E6DFD3" stroke-width="1.5"/>
  <rect x="646" y="122" width="286" height="8" rx="4" fill="#0F6B58"/>
  <text x="666" y="164" font-size="16" font-weight="700" fill="#0F6B58">3. 實戰落地做法</text>
  {render_lines(wrap_cjk(setup, 16, 10), 666, 200, 26)}
</svg>
"""


def extract_and_validate_svg(raw: str) -> str | None:
    """Extract <svg>...</svg> block and validate it is well-formed XML."""
    m = re.search(r"<svg\b[^>]*>.*?</svg>", raw, flags=re.S | re.I)
    if not m:
        return None
    svg = m.group(0).strip()
    try:
        root = ET.fromstring(svg)
        if not root.tag.lower().endswith("svg"):
            return None
        return svg + "\n"
    except ET.ParseError:
        return None


def generate_guide_diagram_svg(
    backend: str,
    cli_path: str | None,
    api_client: Any,
    model: str,
    detail: dict[str, Any],
    summarized: dict[str, Any],
) -> str:
    """Generate a bespoke warm-editorial Traditional Chinese SVG concept diagram for a guide."""
    sys_prompt = (
        "你是一位資深技術資訊圖表設計師，擅長為 AI 工程教學文章繪製清晰易懂的『一張圖看懂』向量資訊圖（SVG）。\n"
        "設計規範（務必嚴格遵守）：\n"
        "1. 輸出單一合法、獨立的 <svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 960 540\" width=\"960\" height=\"540\">。\n"
        "2. 配色風格：暖白米紙底色 #FAF6F0、卡片白 #FFFFFF（邊框 #E6DFD3）、主色赤陶橘 #C96442（淡底 #FAEAE2）、"
        "輔助靛藍 #3730A3（淡底 #EEF2FF）、輔助鼠尾草綠 #0F6B58（淡底 #E6F6F1）、深炭黑字 #1B1917、次要灰字 #545049。\n"
        "3. 字體統一設在 <svg> 上：font-family=\"'Noto Sans TC', 'PingFang TC', -apple-system, sans-serif\"。\n"
        "4. 依文章內容挑選最適合的視覺結構：流程圖（步驟箭頭）、對比圖（舊做法 vs 新做法 / 反模式 vs 最佳實踐）、架構分層圖或決策樹。\n"
        "5. 絕對防跑版與防重疊：\n"
        "   - 每個方塊內文字務必精簡（每行最多 11~14 個中文字），多行請明確拆成多個 <text> 或 <tspan x=... dy=22>。\n"
        "   - 卡片內預留足夠 padding（至少 16px），文字絕不超出方塊邊界或彼此重疊。\n"
        "   - XML 特殊字元（如 & < >）務必跳脫為 &amp; &lt; &gt;。\n"
        "   - 底部加一條橫幅總結『一句話核心 takeaways』。\n"
        "6. 只輸出純 <svg>...</svg> 程式碼，不要加任何說明文字或 markdown 標記。"
    )
    user_prompt = (
        f"請為以下文章繪製一張『一張圖看懂』繁體中文 SVG 資訊圖（viewBox 0 0 960 540）：\n\n"
        f"標題：{detail['title']}\n"
        f"核心摘要：{summarized['summary']}\n"
        f"運作機制與重點：{summarized['mechanism']}\n"
        f"實戰做法：{summarized['setup']}\n\n"
        f"原文大綱節錄：\n{detail.get('body', '')[:7000]}"
    )

    for attempt in range(1, 3):
        try:
            raw = run_llm_text(
                backend=backend,
                cli_path=cli_path,
                api_client=api_client,
                model=model,
                prompt=user_prompt,
                system_prompt=sys_prompt,
                timeout=240,
                max_tokens=8000,
            )
            valid = extract_and_validate_svg(raw)
            if valid:
                return valid
            print(f"    [WARN] SVG attempt {attempt} was not valid XML; retrying...", file=sys.stderr)
        except Exception as exc:
            print(f"    [WARN] SVG attempt {attempt} failed ({exc}); retrying...", file=sys.stderr)

    print("    [WARN] Falling back to structured SVG template.", file=sys.stderr)
    return build_fallback_svg(
        detail["title"],
        summarized["summary"],
        summarized["mechanism"],
        summarized["setup"],
    )


def build_user_prompt(detail: dict[str, Any]) -> str:
    meta_lines = [f"- {k}: {', '.join(v)}" for k, v in detail.get("meta", {}).items()]
    meta_block = "\n".join(meta_lines) if meta_lines else "（無額外中繼資料）"
    return (
        f"請閱讀以下 Claude 官方 Changelog 更新原文，產出繁體中文深度摘要：\n\n"
        f"日期：{detail['date']}\n"
        f"標題：{detail['title']}\n"
        f"官方網址：{detail['url']}\n"
        f"官方摘要：{detail.get('lead') or '（無）'}\n"
        f"官方分類中繼資料：\n{meta_block}\n\n"
        f"正文全文：\n{detail.get('body') or detail.get('lead') or detail['title']}"
    )


def summarize_with_claude_cli(
    cli_path: str,
    model: str,
    detail: dict[str, Any],
) -> dict[str, Any]:
    """Use local Claude Code CLI (Claude Pro/Max subscription, $0 API cost) with JSON Schema output."""
    full_prompt = (
        f"{SYSTEM_PROMPT}\n\n"
        "請直接回傳符合 JSON Schema 的結構化繁體中文摘要。\n\n"
        f"{build_user_prompt(detail)}"
    )
    schema_json = json.dumps(SUMMARY_TOOL["input_schema"], ensure_ascii=False)
    cmd = [
        cli_path,
        "-p",
        "--output-format",
        "json",
        "--no-session-persistence",
        "--tools",
        "",
        "--model",
        model,
        "--json-schema",
        schema_json,
        full_prompt,
    ]
    # Ensure Claude CLI authenticates with the local Pro/Max subscription instead of API billing
    env = os.environ.copy()
    env.pop("ANTHROPIC_API_KEY", None)

    last_err: Exception | None = None
    for attempt in range(1, 4):
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120,
                env=env,
            )
            if proc.returncode != 0:
                raise RuntimeError(
                    f"claude CLI exited {proc.returncode}: {(proc.stderr or proc.stdout).strip()[:400]}"
                )
            envelope = json.loads(proc.stdout)
            if envelope.get("is_error"):
                raise RuntimeError(f"claude CLI returned error: {envelope.get('result')}")
            structured = envelope.get("structured_output")
            if isinstance(structured, dict):
                return build_summary_record(detail, structured)
            raw_result = envelope.get("result")
            if isinstance(raw_result, str) and raw_result.strip():
                parsed = json.loads(raw_result)
                if isinstance(parsed, dict):
                    return build_summary_record(detail, parsed)
            raise RuntimeError("claude CLI response did not contain structured_output JSON.")
        except Exception as exc:
            last_err = exc
            if attempt < 3:
                wait = 3 * attempt
                print(
                    f"  [WARN] Claude CLI attempt {attempt} failed ({exc}); retrying in {wait}s...",
                    file=sys.stderr,
                )
                time.sleep(wait)
    raise RuntimeError(f"Failed to summarize '{detail['title']}' via claude CLI: {last_err}")


def summarize_with_claude(
    client: Any,
    model: str,
    detail: dict[str, Any],
) -> dict[str, Any]:
    """Call Anthropic Claude API with forced Tool Use to generate structured Traditional Chinese summary."""
    user_prompt = build_user_prompt(detail)

    last_err: Exception | None = None
    for attempt in range(1, 4):
        try:
            response = client.messages.create(
                model=model,
                max_tokens=1600,
                temperature=0.2,
                system=SYSTEM_PROMPT,
                tools=[SUMMARY_TOOL],
                tool_choice={"type": "tool", "name": "record_changelog_summary"},
                messages=[{"role": "user", "content": user_prompt}],
            )
            for block in response.content:
                if getattr(block, "type", None) == "tool_use" and block.name == "record_changelog_summary":
                    return build_summary_record(detail, dict(block.input))
            raise RuntimeError("Anthropic response did not contain a tool_use block.")
        except Exception as exc:
            last_err = exc
            if attempt < 3:
                wait = 2 * attempt
                print(
                    f"  [WARN] Anthropic API attempt {attempt} failed ({exc}); retrying in {wait}s...",
                    file=sys.stderr,
                )
                time.sleep(wait)
    raise RuntimeError(f"Failed to summarize '{detail['title']}' after 3 attempts: {last_err}")


def load_data(data_path: Path) -> dict[str, Any]:
    if not data_path.exists():
        return {
            "last_synced_at": "",
            "rss_url": DEFAULT_RSS_URL,
            "items": [],
        }
    with data_path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError(f"Invalid data.json format at {data_path}")
    data.setdefault("rss_url", DEFAULT_RSS_URL)
    data.setdefault("items", [])
    return data


def save_data(data_path: Path, data: dict[str, Any]) -> None:
    data_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = data_path.with_suffix(".json.tmp")
    with tmp_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    tmp_path.replace(data_path)


def sort_items(items: list[dict[str, Any]], source_order: dict[str, int]) -> list[dict[str, Any]]:
    """Sort items by date descending; within the same date preserve official publish order."""
    indexed = list(enumerate(items))

    def sort_key(pair: tuple[int, dict[str, Any]]) -> tuple[int, int, int]:
        orig_idx, item = pair
        d = item.get("date", "1970-01-01")
        try:
            date_ord = date.fromisoformat(d).toordinal()
        except ValueError:
            date_ord = 0
        dedup_key = item_dedup_key(item)
        order = source_order.get(dedup_key, 10_000 + orig_idx)
        return (-date_ord, order, orig_idx)

    indexed.sort(key=sort_key)
    return [item for _, item in indexed]


def send_telegram_notification(new_items: list[dict[str, Any]]) -> None:
    """Send Telegram Bot notification summarizing newly added changelog items."""
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    site_url = os.getenv("SITE_URL", "").strip()

    if not bot_token or not chat_id:
        print("Telegram notification skipped (TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID not set).")
        return

    header = f"🔔 <b>Claude Changelog 新增 {len(new_items)} 則更新</b>\n"
    footer = ""
    if site_url:
        escaped_site = html.escape(site_url, quote=True)
        footer = f'\n\n👉 <a href="{escaped_site}">開啟 Claude Changelog 繁體中文追蹤站</a>'

    lines: list[str] = []
    for item in new_items:
        d = html.escape(item.get("date", ""))
        title = html.escape(item.get("title", ""))
        status = html.escape(item.get("status", ""))
        url = html.escape(item.get("url", ""), quote=True)
        src_key = item.get("source") or SOURCE_CLAUDE_CHANGELOG
        src_label = html.escape(SOURCE_NOTIFY_LABELS.get(src_key, "主站日誌"))
        lines.append(
            f'• <code>[{d}]</code> <b>[{src_label}]</b> [{status}] <a href="{url}">{title}</a>'
        )

    # Respect Telegram's 4096-character limit per message
    max_len = 3900
    messages: list[str] = []
    current = header
    for line in lines:
        addition = ("\n" if current != header else "\n") + line
        if len(current) + len(addition) + len(footer) > max_len:
            messages.append(current)
            current = line
        else:
            current += addition
    current += footer
    messages.append(current)

    api_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    for msg in messages:
        resp = requests.post(
            api_url,
            json={
                "chat_id": chat_id,
                "text": msg,
                "parse_mode": "HTML",
                "disable_web_page_preview": True,
            },
            timeout=20,
        )
        resp.raise_for_status()

    print(f"Telegram notification sent ({len(messages)} message(s)).")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Sync official Claude Changelog updates into data.json with Traditional Chinese summaries."
    )
    parser.add_argument(
        "--since",
        type=str,
        default=None,
        help="Only include updates published on or after YYYY-MM-DD (also enables paginated backfill).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Discover and print new updates without calling LLM, writing data.json, or sending notifications.",
    )
    parser.add_argument(
        "--test-telegram",
        action="store_true",
        help="Send a test Telegram notification using the latest item in data.json and exit.",
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "data.json",
        help="Path to data.json (default: project root data.json).",
    )
    parser.add_argument(
        "--docs-state",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "state" / "known_docs_urls.json",
        help="Path to known Claude Code docs state file (default: state/known_docs_urls.json).",
    )
    parser.add_argument(
        "--claude-dev-state",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "state" / "known_claude_dev_urls.json",
        help="Path to known claude.dev URLs state file (default: state/known_claude_dev_urls.json).",
    )
    parser.add_argument(
        "--claude-resources-state",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "state" / "known_claude_resources_urls.json",
        help="Path to known claude.com/resources URLs state file (default: state/known_claude_resources_urls.json).",
    )
    parser.add_argument(
        "--claude-code-limit",
        type=int,
        default=DEFAULT_CLAUDE_CODE_LIMIT,
        help=f"Number of latest Claude Code versions to seed on initial sync (default: {DEFAULT_CLAUDE_CODE_LIMIT}).",
    )
    parser.add_argument(
        "--claude-dev-limit",
        type=int,
        default=DEFAULT_CLAUDE_DEV_LIMIT,
        help=f"Number of latest claude.dev guides to seed on initial sync (default: {DEFAULT_CLAUDE_DEV_LIMIT}).",
    )
    parser.add_argument(
        "--claude-resources-limit",
        type=int,
        default=DEFAULT_CLAUDE_RESOURCES_LIMIT,
        help=f"Max claude.com/resources items to ingest during --backfill-claude-resources (default: {DEFAULT_CLAUDE_RESOURCES_LIMIT}).",
    )
    parser.add_argument(
        "--backfill-claude-dev",
        action="store_true",
        help="Scan up to --claude-dev-limit older claude.dev articles even after initial sync.",
    )
    parser.add_argument(
        "--backfill-claude-resources",
        action="store_true",
        help="Scan up to --claude-resources-limit older claude.com/resources items even after initial sync.",
    )
    parser.add_argument(
        "--no-notify",
        action="store_true",
        help="Skip sending Telegram notifications even when new updates are found.",
    )
    parser.add_argument(
        "--rss-url",
        type=str,
        default=os.getenv("CLAUDE_RSS_URL", DEFAULT_RSS_URL),
        help=f"Official RSS URL (default: {DEFAULT_RSS_URL}).",
    )
    parser.add_argument(
        "--backend",
        choices=["auto", "claude-cli", "anthropic-api"],
        default=os.getenv("LLM_BACKEND", "auto"),
        help="Summarization backend: auto, claude-cli (local Pro/Max subscription, $0 API cost), or anthropic-api.",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help="Model override (default: 'sonnet' for claude-cli, 'claude-sonnet-5-5' for anthropic-api).",
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=10,
        help="Maximum changelog index pages to scan during --since backfill (default: 10).",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.25,
        help="Delay in seconds between detail page requests (default: 0.25).",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help="Number of parallel LLM summarization/translation workers (default: 1).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    load_dotenv_file(Path(__file__).resolve().parent.parent / ".env")
    args = parse_args(argv)

    if args.test_telegram:
        data = load_data(args.data)
        sample = data.get("items", [])[:1] or [
            {
                "date": datetime.now(TAIPEI_TZ).strftime("%Y-%m-%d"),
                "title": "Claude Changelog Tracker 測試通知",
                "status": "整合上線",
                "url": CHANGELOG_INDEX_URL,
            }
        ]
        if not os.getenv("TELEGRAM_BOT_TOKEN", "").strip() or not os.getenv("TELEGRAM_CHAT_ID", "").strip():
            print(
                "Error: Please set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in .env before testing.",
                file=sys.stderr,
            )
            return 1
        send_telegram_notification(sample)
        return 0

    since_date: date | None = None
    explicit_since = False
    if args.since:
        try:
            since_date = date.fromisoformat(args.since)
            explicit_since = True
        except ValueError:
            print(f"Error: --since must be in YYYY-MM-DD format, got '{args.since}'", file=sys.stderr)
            return 2

    data = load_data(args.data)
    existing_items: list[dict[str, Any]] = data.get("items", [])

    # When running incremental sync without --since, preserve the tracked floor date
    # so older RSS items whose CMS pubDate was refreshed do not get backfilled unexpectedly.
    effective_floor: date | None = since_date
    if effective_floor is None:
        raw_tracked = data.get("tracked_since")
        if raw_tracked:
            try:
                effective_floor = date.fromisoformat(str(raw_tracked))
            except ValueError:
                effective_floor = None
        if effective_floor is None and existing_items:
            valid_dates = []
            for item in existing_items:
                try:
                    valid_dates.append(date.fromisoformat(str(item.get("date", ""))))
                except ValueError:
                    pass
            if valid_dates:
                effective_floor = min(valid_dates)
    existing_keys: set[str] = set()
    existing_ids: set[str] = set()
    for item in existing_items:
        existing_keys.add(item_dedup_key(item))
        if item.get("id"):
            existing_ids.add(str(item["id"]))
        url_key = normalize_url(item.get("url", ""))
        if url_key:
            existing_keys.add(url_key)

    session = requests.Session()
    session.headers.update(REQUEST_HEADERS)

    # ------------------------------------------------------------------
    # Source 1: Main Claude Changelog (RSS + official index)
    # ------------------------------------------------------------------
    print(f"Fetching official RSS feed: {args.rss_url}")
    rss_candidates = fetch_rss_candidates(session, args.rss_url)
    print(f"  -> {len(rss_candidates)} entries from RSS")

    print(f"Fetching official changelog index: {CHANGELOG_INDEX_URL}")
    index_candidates = fetch_index_candidates(
        session,
        since_date=since_date,
        max_pages=args.max_pages,
    )
    print(f"  -> {len(index_candidates)} entries from changelog index")

    all_candidates = merge_candidates(index_candidates, rss_candidates)
    source_order: dict[str, int] = {c.url: idx for idx, c in enumerate(all_candidates)}

    pending_candidates: list[CandidateEntry] = []
    for c in all_candidates:
        if c.url in existing_keys or c.guid in existing_keys:
            continue
        if effective_floor and c.hint_date:
            try:
                hint_d = date.fromisoformat(c.hint_date)
                if hint_d < effective_floor - timedelta(days=1):
                    continue
            except ValueError:
                pass
        pending_candidates.append(c)

    new_details: list[dict[str, Any]] = []
    for idx, cand in enumerate(pending_candidates):
        if idx > 0 and args.delay > 0:
            time.sleep(args.delay)
        try:
            detail = fetch_detail_page(session, cand)
        except Exception as exc:
            print(f"  [WARN] Failed to fetch detail page {cand.url}: {exc}", file=sys.stderr)
            continue

        if effective_floor:
            try:
                if date.fromisoformat(detail["date"]) < effective_floor:
                    continue
            except ValueError:
                pass

        new_details.append(detail)

    # ------------------------------------------------------------------
    # Source 2 & 3: Claude Code Docs index (llms.txt) + Claude Code Changelog
    # ------------------------------------------------------------------
    today_str = datetime.now(TAIPEI_TZ).strftime("%Y-%m-%d")
    llms_entries: list[dict[str, str]] = []
    changelog_md_url = DEFAULT_CLAUDE_CODE_CHANGELOG_MD_URL
    known_docs_to_save: set[str] | None = None

    print(f"Fetching Claude Code docs index: {CLAUDE_CODE_LLMS_TXT_URL}")
    try:
        llms_entries, changelog_md_url = fetch_llms_txt_entries(session, CLAUDE_CODE_LLMS_TXT_URL)
        print(f"  -> {len(llms_entries)} doc pages in llms.txt (changelog: {changelog_md_url})")
    except Exception as exc:
        print(f"  [WARN] Failed to fetch llms.txt: {exc}", file=sys.stderr)

    # Source 2: Claude Code Changelog (latest 5 on initial run, incremental thereafter)
    print(f"Fetching Claude Code changelog: {changelog_md_url}")
    try:
        cc_details = fetch_claude_code_changelog_details(
            session,
            changelog_md_url=changelog_md_url,
            existing_ids=existing_ids,
            initial_limit=args.claude_code_limit,
        )
        print(f"  -> {len(cc_details)} new Claude Code version(s)")
        for offset, d in enumerate(cc_details):
            source_order[d["id"]] = 2000 + offset
            new_details.append(d)
    except Exception as exc:
        print(f"  [WARN] Failed to fetch Claude Code changelog: {exc}", file=sys.stderr)

    # Source 3: Claude Code Docs Diff (llms.txt vs state/known_docs_urls.json)
    if llms_entries:
        known_docs = load_known_docs_state(args.docs_state)
        all_current_doc_urls = {e["url"] for e in llms_entries}
        entries_by_url = {e["url"]: e for e in llms_entries}
        seed_doc_url = normalize_doc_url(INITIAL_SEED_DOC_URL)

        if known_docs is None:
            # First initialization: baseline all current llms.txt URLs without flooding data.json,
            # and specially ingest /eval-builder once to validate the pipeline.
            print(
                f"Initializing {args.docs_state} baseline with {len(all_current_doc_urls)} URLs "
                f"(seeding {seed_doc_url})..."
            )
            docs_to_ingest = (
                [entries_by_url[seed_doc_url]]
                if seed_doc_url in entries_by_url and seed_doc_url not in existing_keys
                else []
            )
            known_docs_to_save = set(all_current_doc_urls)
        else:
            new_doc_urls = sorted(
                u
                for u in all_current_doc_urls - known_docs
                if not u.endswith("/changelog") and u not in existing_keys
            )
            print(f"  -> {len(new_doc_urls)} newly added doc page(s) in llms.txt")
            docs_to_ingest = [entries_by_url[u] for u in new_doc_urls]
            if new_doc_urls or (all_current_doc_urls - known_docs):
                known_docs_to_save = known_docs | all_current_doc_urls

        for offset, doc_entry in enumerate(docs_to_ingest):
            if offset > 0 and args.delay > 0:
                time.sleep(args.delay)
            try:
                doc_detail = fetch_doc_page_detail(session, doc_entry, today_str)
                source_order[doc_detail["url"]] = 4000 + offset
                new_details.append(doc_detail)
            except Exception as exc:
                print(
                    f"  [WARN] Failed to fetch doc page {doc_entry['url']}: {exc}",
                    file=sys.stderr,
                )

    # ------------------------------------------------------------------
    # Source 4: claude.dev Blog (guides + full zh-TW translation + SVG diagram)
    # ------------------------------------------------------------------
    known_dev_to_save: set[str] | None = None
    print(f"Fetching claude.dev blog RSS: {CLAUDE_DEV_RSS_URL}")
    try:
        known_dev_urls = load_url_state(args.claude_dev_state)
        dev_details, updated_dev_urls = fetch_claude_dev_details(
            session,
            existing_keys=existing_keys,
            existing_ids=existing_ids,
            known_dev_urls=known_dev_urls,
            initial_limit=args.claude_dev_limit,
            backfill=args.backfill_claude_dev,
            rss_url=CLAUDE_DEV_RSS_URL,
        )
        if known_dev_urls is None or updated_dev_urls != known_dev_urls:
            known_dev_to_save = updated_dev_urls
        print(f"  -> {len(dev_details)} new claude.dev guide(s) (total in RSS: {len(updated_dev_urls)})")
        for offset, d in enumerate(dev_details):
            source_order[normalize_url(d["url"])] = 6000 + offset
            new_details.append(d)
    except Exception as exc:
        print(f"  [WARN] Failed to fetch claude.dev RSS: {exc}", file=sys.stderr)

    # ------------------------------------------------------------------
    # Source 5: claude.com/resources (Articles + Guides + Webinars, full zh-TW translation + SVG diagram)
    # ------------------------------------------------------------------
    known_resources_to_save: set[str] | None = None
    print(f"Fetching Claude Resources (Articles + Guides + Webinars): {CLAUDE_RESOURCES_URL}")
    try:
        known_resources_urls = load_url_state(args.claude_resources_state)
        res_details, updated_res_urls = fetch_claude_resources_details(
            session,
            existing_keys=existing_keys,
            existing_ids=existing_ids,
            known_resources_urls=known_resources_urls,
            effective_floor=effective_floor,
            limit=args.claude_resources_limit,
            backfill=args.backfill_claude_resources,
            delay=args.delay,
        )
        if known_resources_urls is None or updated_res_urls != known_resources_urls:
            known_resources_to_save = updated_res_urls
        print(
            f"  -> {len(res_details)} new Claude Resources item(s) "
            f"(total tracked URLs: {len(updated_res_urls)})"
        )
        for offset, d in enumerate(res_details):
            source_order[normalize_url(d["url"])] = 8000 + offset
            new_details.append(d)
    except Exception as exc:
        print(f"  [WARN] Failed to fetch Claude Resources: {exc}", file=sys.stderr)

    now_iso = datetime.now(TAIPEI_TZ).isoformat(timespec="seconds")

    if not new_details:
        print("No new updates found.")
        if not args.dry_run:
            data["last_synced_at"] = now_iso
            data["rss_url"] = args.rss_url
            if explicit_since and since_date:
                data["tracked_since"] = since_date.isoformat()
            save_data(args.data, data)
            if known_docs_to_save is not None:
                save_known_docs_state(args.docs_state, known_docs_to_save, CLAUDE_CODE_LLMS_TXT_URL, now_iso)
            if known_dev_to_save is not None:
                save_url_state(args.claude_dev_state, known_dev_to_save, CLAUDE_DEV_RSS_URL, now_iso)
            if known_resources_to_save is not None:
                save_url_state(args.claude_resources_state, known_resources_to_save, CLAUDE_RESOURCES_URL, now_iso)
        return 0

    if args.dry_run:
        print(f"[DRY RUN] Found {len(new_details)} new update(s):")
        for d in new_details:
            src_label = SOURCE_NOTIFY_LABELS.get(d.get("source", SOURCE_CLAUDE_CHANGELOG), "主站日誌")
            print(f"  - [{d['date']}] [{src_label}] {d['title']} ({d['url']})")
        return 0

    backend = args.backend
    api_key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    cli_path = find_claude_cli()

    if backend == "auto":
        if api_key:
            backend = "anthropic-api"
        elif cli_path:
            backend = "claude-cli"
        else:
            print(
                "Error: Neither ANTHROPIC_API_KEY nor local 'claude' CLI was found.",
                file=sys.stderr,
            )
            return 1

    repo_root = args.data.resolve().parent
    guides_dir = repo_root / "guides"
    diagrams_dir = repo_root / "assets" / "diagrams"
    media_dir = repo_root / "assets" / "media"

    new_items: list[dict[str, Any]] = []
    api_client: Any = None
    if backend == "claude-cli":
        if not cli_path:
            print(
                "Error: --backend claude-cli selected, but 'claude' CLI was not found.",
                file=sys.stderr,
            )
            return 1
        model = args.model or os.getenv("CLAUDE_CLI_MODEL", DEFAULT_CLAUDE_CLI_MODEL)
        print(
            f"Summarizing {len(new_details)} new update(s) via local Claude CLI "
            f"(model='{model}', subscription auth)..."
        )
    else:
        if not api_key:
            print(
                "Error: ANTHROPIC_API_KEY environment variable is required for anthropic-api backend.",
                file=sys.stderr,
            )
            return 1
        from anthropic import Anthropic

        model = args.model or os.getenv("ANTHROPIC_MODEL", DEFAULT_ANTHROPIC_MODEL)
        api_client = Anthropic(api_key=api_key)
        print(f"Summarizing {len(new_details)} new update(s) with Anthropic API model '{model}'...")

    save_lock = threading.Lock()
    workers = max(1, int(args.workers or 1))

    def _process_one(idx_and_detail: tuple[int, dict[str, Any]]) -> dict[str, Any]:
        idx, detail = idx_and_detail
        print(f"  [{idx}/{len(new_details)}] [{detail['date']}] {detail['title']}", flush=True)
        if backend == "claude-cli":
            summarized = summarize_with_claude_cli(cli_path, model, detail)
        else:
            summarized = summarize_with_claude(api_client, model, detail)

        # For claude.dev & claude.com/resources items, also generate full zh-TW Markdown translation + editorial SVG diagram
        if detail.get("source") in (SOURCE_CLAUDE_DEV_BLOG, SOURCE_CLAUDE_RESOURCES):
            slug = detail.get("slug") or extract_slug(detail["url"])
            guides_dir.mkdir(parents=True, exist_ok=True)
            diagrams_dir.mkdir(parents=True, exist_ok=True)

            print(f"    [{idx}/{len(new_details)}] Generating editorial SVG diagram ({slug}.svg)...", flush=True)
            svg_code = generate_guide_diagram_svg(
                backend=backend,
                cli_path=cli_path,
                api_client=api_client,
                model=model,
                detail=detail,
                summarized=summarized,
            )
            svg_path = diagrams_dir / f"{slug}.svg"
            svg_path.write_text(svg_code, encoding="utf-8")
            summarized["diagram"] = f"./assets/diagrams/{slug}.svg"

            print(f"    [{idx}/{len(new_details)}] Translating full article to Traditional Chinese ({slug}.md)...", flush=True)
            translated_md = translate_guide_markdown(
                backend=backend,
                cli_path=cli_path,
                api_client=api_client,
                model=model,
                detail=detail,
            )
            if detail.get("source") == SOURCE_CLAUDE_DEV_BLOG:
                local_session = requests.Session()
                local_session.headers.update(REQUEST_HEADERS)
                translated_md = localize_guide_media(local_session, translated_md, media_dir)
                translated_md = embed_claude_dev_inline_svgs(
                    session=local_session,
                    article_url=detail["url"],
                    slug=slug,
                    md_text=translated_md,
                    media_dir=media_dir,
                )
            guide_path = guides_dir / f"{slug}.md"
            guide_path.write_text(translated_md, encoding="utf-8")
            summarized["translation_path"] = f"./guides/{slug}.md"

        with save_lock:
            new_items.append(summarized)
            existing_keys.add(item_dedup_key(summarized))

            # Incremental checkpoint save after each item so long backfills can resume seamlessly
            checkpoint_combined = existing_items + new_items
            checkpoint_deduped: list[dict[str, Any]] = []
            checkpoint_seen: set[str] = set()
            for item in checkpoint_combined:
                key = item_dedup_key(item)
                if key in checkpoint_seen:
                    continue
                checkpoint_seen.add(key)
                checkpoint_deduped.append(item)
            data["last_synced_at"] = datetime.now(TAIPEI_TZ).isoformat(timespec="seconds")
            data["rss_url"] = args.rss_url
            if explicit_since and since_date:
                existing_tracked = data.get("tracked_since")
                if not existing_tracked or since_date.isoformat() < str(existing_tracked):
                    data["tracked_since"] = since_date.isoformat()
            data["items"] = sort_items(checkpoint_deduped, source_order)
            save_data(args.data, data)
            print(f"    [{idx}/{len(new_details)}] Saved checkpoint ({len(new_items)}/{len(new_details)} done).", flush=True)
        return summarized

    indexed_details = list(enumerate(new_details, 1))
    if workers == 1:
        for pair in indexed_details:
            _process_one(pair)
    else:
        print(f"Running with {workers} parallel workers...", flush=True)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = [pool.submit(_process_one, pair) for pair in indexed_details]
            for fut in as_completed(futures):
                fut.result()

    combined_items = existing_items + new_items
    # Final dedup pass by source-aware unique key
    deduped: list[dict[str, Any]] = []
    seen_final: set[str] = set()
    for item in combined_items:
        key = item_dedup_key(item)
        if key in seen_final:
            continue
        seen_final.add(key)
        deduped.append(item)

    data["last_synced_at"] = now_iso
    data["rss_url"] = args.rss_url
    if explicit_since and since_date:
        existing_tracked = data.get("tracked_since")
        if not existing_tracked or since_date.isoformat() < str(existing_tracked):
            data["tracked_since"] = since_date.isoformat()
    data["items"] = sort_items(deduped, source_order)
    save_data(args.data, data)
    if known_docs_to_save is not None:
        save_known_docs_state(args.docs_state, known_docs_to_save, CLAUDE_CODE_LLMS_TXT_URL, now_iso)
    if known_dev_to_save is not None:
        save_url_state(args.claude_dev_state, known_dev_to_save, CLAUDE_DEV_RSS_URL, now_iso)
    if known_resources_to_save is not None:
        save_url_state(args.claude_resources_state, known_resources_to_save, CLAUDE_RESOURCES_URL, now_iso)
    print(f"Saved {len(new_items)} new update(s) to {args.data} (total: {len(data['items'])}).")

    if not args.no_notify:
        try:
            send_telegram_notification(new_items)
        except Exception as exc:
            print(f"[WARN] Failed to send Telegram notification: {exc}", file=sys.stderr)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
