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

Summarization:
- Local Claude Code CLI (Claude Pro/Max subscription, $0 API cost) via JSON Schema
- Optional Anthropic Claude API via forced Tool Use

Notification:
- Telegram Bot API with source labels (only when >= 1 new item is added and not --dry-run)
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlparse

import feedparser
import requests
from bs4 import BeautifulSoup

DEFAULT_RSS_URL = "https://claude.com/changelog/rss.xml"
CHANGELOG_INDEX_URL = "https://claude.com/changelog"
CLAUDE_CODE_LLMS_TXT_URL = "https://code.claude.com/docs/llms.txt"
DEFAULT_CLAUDE_CODE_CHANGELOG_MD_URL = "https://code.claude.com/docs/en/changelog.md"
CLAUDE_CODE_CHANGELOG_WEB_URL = "https://code.claude.com/docs/en/changelog"
INITIAL_SEED_DOC_URL = "https://code.claude.com/docs/en/eval-builder"
DEFAULT_CLAUDE_CODE_LIMIT = 5
DEFAULT_ANTHROPIC_MODEL = "claude-sonnet-5-5"
DEFAULT_CLAUDE_CLI_MODEL = "sonnet"
VALID_STATUSES = ["GA", "Beta", "整合上線", "退役", "改版", "政策更新"]
TAIPEI_TZ = timezone(timedelta(hours=8))

SOURCE_CLAUDE_CHANGELOG = "claude-changelog"
SOURCE_CLAUDE_CODE_CHANGELOG = "claude-code-changelog"
SOURCE_CLAUDE_CODE_DOCS = "claude-code-docs"

SOURCE_NOTIFY_LABELS = {
    SOURCE_CLAUDE_CHANGELOG: "主站日誌",
    SOURCE_CLAUDE_CODE_CHANGELOG: "Claude Code",
    SOURCE_CLAUDE_CODE_DOCS: "Claude Code Docs",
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
                    "改版（介面或指標／架構調整）、政策更新（安全、合規或使用政策調整）。"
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


def fetch_claude_code_changelog_details(
    session: requests.Session,
    changelog_md_url: str,
    existing_ids: set[str],
    initial_limit: int = DEFAULT_CLAUDE_CODE_LIMIT,
) -> list[dict[str, Any]]:
    """Parse Claude Code changelog Markdown by version blocks and return new version details."""
    resp = session.get(changelog_md_url, timeout=30)
    resp.raise_for_status()
    text = strip_markdown_frontmatter(resp.text)

    matches = list(re.finditer(r"^\*\*(\d+\.\d+\.\d+)\*\*\s*$", text, re.M))
    if not matches:
        # Fallback for heading-style changelogs (## 2.1.347 or ## v2.1.347)
        matches = list(re.finditer(r"^##\s+v?(\d+\.\d+\.\d+)\b.*$", text, re.M))

    has_existing_cc = any(eid.startswith("claude-code-v") for eid in existing_ids)
    max_scan = len(matches) if has_existing_cc else min(initial_limit, len(matches))

    new_details: list[dict[str, Any]] = []
    today_str = datetime.now(TAIPEI_TZ).strftime("%Y-%m-%d")

    for idx in range(max_scan):
        m = matches[idx]
        version = m.group(1).strip()
        item_id = f"claude-code-v{version}"

        if item_id in existing_ids:
            # Stop immediately on first already-known version during incremental runs
            # so older historical versions are never backfilled unexpectedly.
            if has_existing_cc:
                break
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


def load_known_docs_state(state_path: Path) -> set[str] | None:
    """Return known canonical doc URLs, or None if state file has not been initialized yet."""
    if not state_path.exists():
        return None
    with state_path.open("r", encoding="utf-8") as f:
        raw = json.load(f)
    urls = raw.get("urls", []) if isinstance(raw, dict) else []
    return {normalize_doc_url(u) for u in urls if u}


def save_known_docs_state(state_path: Path, urls: set[str], llms_txt_url: str, now_iso: str) -> None:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "updated_at": now_iso,
        "llms_txt_url": llms_txt_url,
        "urls": sorted(urls),
    }
    tmp_path = state_path.with_suffix(".json.tmp")
    with tmp_path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
        f.write("\n")
    tmp_path.replace(state_path)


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
    status = result.get("status", "整合上線")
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
    return {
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
        "--claude-code-limit",
        type=int,
        default=DEFAULT_CLAUDE_CODE_LIMIT,
        help=f"Number of latest Claude Code versions to seed on initial sync (default: {DEFAULT_CLAUDE_CODE_LIMIT}).",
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

    new_items: list[dict[str, Any]] = []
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
        for idx, detail in enumerate(new_details, 1):
            print(f"  [{idx}/{len(new_details)}] [{detail['date']}] {detail['title']}")
            summarized = summarize_with_claude_cli(cli_path, model, detail)
            new_items.append(summarized)
            existing_keys.add(normalize_url(summarized["url"]))
    else:
        if not api_key:
            print(
                "Error: ANTHROPIC_API_KEY environment variable is required for anthropic-api backend.",
                file=sys.stderr,
            )
            return 1
        from anthropic import Anthropic

        model = args.model or os.getenv("ANTHROPIC_MODEL", DEFAULT_ANTHROPIC_MODEL)
        client = Anthropic(api_key=api_key)
        print(f"Summarizing {len(new_details)} new update(s) with Anthropic API model '{model}'...")
        for idx, detail in enumerate(new_details, 1):
            print(f"  [{idx}/{len(new_details)}] [{detail['date']}] {detail['title']}")
            summarized = summarize_with_claude(client, model, detail)
            new_items.append(summarized)
            existing_keys.add(normalize_url(summarized["url"]))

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
    print(f"Saved {len(new_items)} new update(s) to {args.data} (total: {len(data['items'])}).")

    if not args.no_notify:
        try:
            send_telegram_notification(new_items)
        except Exception as exc:
            print(f"[WARN] Failed to send Telegram notification: {exc}", file=sys.stderr)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
