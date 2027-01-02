from __future__ import annotations

import re
from playwright.sync_api import Page, expect


def _goto_mobile_home(page: Page, base_url: str) -> None:
    page.goto(base_url, wait_until="domcontentloaded")
    expect(page.locator("article.card").first).to_be_visible(timeout=10_000)


def _assert_no_horizontal_overflow(page: Page) -> None:
    overflow = page.evaluate(
        "() => document.documentElement.scrollWidth - window.innerWidth"
    )
    assert overflow <= 1, f"Horizontal overflow detected on mobile: {overflow}px"


def test_mobile_layout_no_overflow_and_dock_visible(mobile_page: Page, base_url: str) -> None:
    _goto_mobile_home(mobile_page, base_url)
    expect(mobile_page.locator("#mobileBottomDock")).to_be_visible()
    _assert_no_horizontal_overflow(mobile_page)

    # Expanding first card should still not cause horizontal overflow
    mobile_page.locator("article.card .card-header").first.click()
    _assert_no_horizontal_overflow(mobile_page)


def test_mobile_dock_timeline_and_filter_drawers(
    mobile_page: Page, base_url: str, site_data: dict
) -> None:
    _goto_mobile_home(mobile_page, base_url)
    total = len(site_data["items"])

    # Open & close timeline drawer
    mobile_page.locator("#dockTimelineBtn").click()
    expect(mobile_page.locator("#sidebar")).to_have_class(re.compile(r"\bopen\b"))
    mobile_page.locator("#closeSidebarBtn").click()
    expect(mobile_page.locator("#sidebar")).not_to_have_class(re.compile(r"\bopen\b"))

    # Open filter drawer and use mobile search input
    mobile_page.locator("#dockFilterBtn").click()
    expect(mobile_page.locator("#filterPanel")).to_have_class(re.compile(r"\bopen\b"))

    keyword = site_data["items"][0]["title"][:6].strip()
    mobile_page.locator("#mobileSearchInput").fill(keyword)
    mobile_page.locator("#applyFilterBtn").click()
    expect(mobile_page.locator("#filterPanel")).not_to_have_class(re.compile(r"\bopen\b"))

    filtered = mobile_page.locator("article.card").count()
    assert 1 <= filtered <= total


def test_mobile_card_favorite_and_reader(mobile_page: Page, base_url: str) -> None:
    _goto_mobile_home(mobile_page, base_url)

    # Mobile favorite action button on card
    first_mobile_fav = mobile_page.locator("article.card .mobile-card-btn[data-fav-item]").first
    expect(first_mobile_fav).to_be_visible()
    first_mobile_fav.click()
    expect(first_mobile_fav).to_have_attribute("aria-pressed", "true")

    # Switch to favorites view via dock
    mobile_page.locator("#dockFavBtn").click()
    expect(mobile_page.locator("article.card")).to_have_count(1)
    # Switch back to feed
    mobile_page.locator("#dockFeedBtn").click()

    # Open translation reader from mobile card CTA
    mobile_reader_btn = mobile_page.locator("article.card .mobile-card-btn[data-open-reader]").first
    expect(mobile_reader_btn).to_be_visible()
    mobile_reader_btn.click()

    overlay = mobile_page.locator("#readerOverlay")
    expect(overlay).to_have_class(re.compile(r"\bopen\b"))
    expect(mobile_page.locator("#readerBody")).not_to_have_text(re.compile(r"^\s*$"), timeout=10_000)
    _assert_no_horizontal_overflow(mobile_page)

    # On mobile, reader uses #readerBackBtn (while desktop uses #closeReaderBtn)
    back_btn = mobile_page.locator("#readerBackBtn")
    if back_btn.is_visible():
        back_btn.click()
    else:
        mobile_page.locator("#closeReaderBtn").click()
    expect(overlay).not_to_have_class(re.compile(r"\bopen\b"))


def test_mobile_lightbox_toolbar_no_overflow(mobile_page: Page, base_url: str) -> None:
    _goto_mobile_home(mobile_page, base_url)

    diagram_card = mobile_page.locator("article.card:has(.diagram-img-btn)").first
    header = diagram_card.locator(".card-header")
    if header.get_attribute("aria-expanded") != "true":
        header.click()

    diagram_card.locator(".diagram-img-btn").first.click()
    lightbox = mobile_page.locator("#lightboxOverlay")
    expect(lightbox).to_have_class(re.compile(r"\bopen\b"))
    expect(mobile_page.locator("#lightboxColorBtn")).to_be_visible()
    _assert_no_horizontal_overflow(mobile_page)

    toolbar_overflow = mobile_page.evaluate(
        "() => { const t = document.querySelector('.lightbox-toolbar'); return t ? t.scrollWidth - t.clientWidth : 0; }"
    )
    assert toolbar_overflow <= 1, f"Lightbox toolbar overflow on mobile: {toolbar_overflow}px"

    mobile_page.locator("#closeLightboxBtn").click()
    expect(lightbox).not_to_have_class(re.compile(r"\bopen\b"))


def test_mobile_search_highlights_and_no_overflow(
    mobile_page: Page, base_url: str, site_data: dict
) -> None:
    _goto_mobile_home(mobile_page, base_url)
    mobile_page.locator("#dockFilterBtn").click()
    expect(mobile_page.locator("#filterPanel")).to_have_class(re.compile(r"\bopen\b"))

    keyword = site_data["items"][0]["title"][:6].strip()
    mobile_page.locator("#mobileSearchInput").fill(keyword)
    mobile_page.locator("#applyFilterBtn").click()
    expect(mobile_page.locator("#filterPanel")).not_to_have_class(re.compile(r"\bopen\b"))

    marks = mobile_page.locator("article.card mark.search-mark")
    expect(marks.first).to_be_visible()
    _assert_no_horizontal_overflow(mobile_page)

    mobile_page.locator("#clearFiltersBtn").click()
    expect(mobile_page.locator("mark.search-mark")).to_have_count(0)
    _assert_no_horizontal_overflow(mobile_page)


def test_mobile_reader_toc_no_overflow(
    mobile_page: Page, base_url: str, site_data: dict
) -> None:
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    target_item = None
    for item in site_data["items"]:
        tp = item.get("translation_path")
        if not tp:
            continue
        md_path = root / tp.lstrip("./")
        if not md_path.exists():
            continue
        h2_count = len(re.findall(r"^##\s+", md_path.read_text(encoding="utf-8"), re.M))
        if h2_count >= 4:
            target_item = item
            break

    assert target_item is not None, "Expected at least one guide with >= 4 H2 headings"

    mobile_page.goto(
        f"{base_url}/?item={target_item['id']}&view=reader",
        wait_until="domcontentloaded",
    )
    overlay = mobile_page.locator("#readerOverlay")
    expect(overlay).to_have_class(re.compile(r"\bopen\b"), timeout=10_000)
    expect(mobile_page.locator("#readerMeta .reader-reading-time")).to_have_text(
        re.compile(r"^約\s*\d+\s*分鐘閱讀$"), timeout=10_000
    )

    toc = mobile_page.locator("#readerToc")
    expect(toc).to_be_visible()
    _assert_no_horizontal_overflow(mobile_page)

    toc.locator("summary").click()
    expect(toc).to_have_attribute("open", "")
    body_overflow = mobile_page.evaluate(
        "() => { const b = document.getElementById('readerBody'); return b ? b.scrollWidth - b.clientWidth : 0; }"
    )
    assert body_overflow <= 1, f"Reader body horizontal overflow on mobile: {body_overflow}px"

    toc_links = toc.locator("a[data-reader-jump]")
    toc_links.last.click()
    mobile_page.wait_for_function(
        "() => { const b = document.getElementById('readerBody'); return b && b.scrollTop > 20; }",
        timeout=5_000,
    )
    _assert_no_horizontal_overflow(mobile_page)


def test_mobile_reader_code_block_copy_and_no_overflow(
    mobile_page: Page, base_url: str, site_data: dict
) -> None:
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    target_item = None
    for item in site_data["items"]:
        tp = item.get("translation_path")
        if not tp:
            continue
        md_path = root / tp.lstrip("./")
        if not md_path.exists():
            continue
        text = md_path.read_text(encoding="utf-8")
        if "```json" in text and "```shell" in text:
            target_item = item
            break

    assert target_item is not None, "Expected at least one guide with json and shell blocks"

    mobile_page.goto(
        f"{base_url}/?item={target_item['id']}&view=reader",
        wait_until="domcontentloaded",
    )
    overlay = mobile_page.locator("#readerOverlay")
    expect(overlay).to_have_class(re.compile(r"\bopen\b"), timeout=10_000)

    json_block = mobile_page.locator('.reader-code-block[data-code-lang="json"]').first
    expect(json_block.locator(".reader-code-lang")).to_have_text("JSON", timeout=10_000)
    copy_btn = json_block.locator("button[data-copy-code]")
    expect(copy_btn).to_be_visible()

    btn_height = copy_btn.evaluate("el => el.getBoundingClientRect().height")
    assert btn_height >= 34, f"Mobile copy button target too small: {btn_height}px"

    _assert_no_horizontal_overflow(mobile_page)
    body_overflow = mobile_page.evaluate(
        "() => { const b = document.getElementById('readerBody'); return b ? b.scrollWidth - b.clientWidth : 0; }"
    )
    assert body_overflow <= 1, f"Reader body horizontal overflow with code blocks: {body_overflow}px"

    copy_btn.click()
    expect(copy_btn).to_have_class(re.compile(r"\bis-copied\b"))
    expect(copy_btn.locator(".reader-code-copy-label")).to_have_text("已複製")


def test_mobile_back_to_top_pill_hidden(mobile_page: Page, base_url: str) -> None:
    _goto_mobile_home(mobile_page, base_url)
    mobile_page.evaluate("() => window.scrollTo({ top: 1200, behavior: 'auto' })")
    mobile_page.wait_for_timeout(150)
    expect(mobile_page.locator("#backToTopBtn")).to_be_hidden()
    expect(mobile_page.locator("#dockFeedBtn")).to_be_visible()
    _assert_no_horizontal_overflow(mobile_page)


def test_mobile_reader_prev_next_navigation_no_overflow(
    mobile_page: Page, base_url: str, site_data: dict
) -> None:
    translated = [i for i in site_data["items"] if i.get("translation_path")]
    assert len(translated) >= 2, "Expected at least 2 translated guides"
    first_item, second_item = translated[0], translated[1]

    mobile_page.goto(
        f"{base_url}/?item={first_item['id']}&view=reader",
        wait_until="domcontentloaded",
    )
    overlay = mobile_page.locator("#readerOverlay")
    expect(overlay).to_have_class(re.compile(r"\bopen\b"), timeout=10_000)

    next_btn = mobile_page.locator("#readerBody .reader-article-nav-btn.is-next")
    expect(next_btn).to_be_visible(timeout=10_000)
    next_btn.scroll_into_view_if_needed()
    assert next_btn.evaluate("el => el.getBoundingClientRect().height") >= 44
    _assert_no_horizontal_overflow(mobile_page)
    body_overflow = mobile_page.evaluate(
        "() => { const b = document.getElementById('readerBody'); return b ? b.scrollWidth - b.clientWidth : 0; }"
    )
    assert body_overflow <= 1, f"Reader body horizontal overflow with prev/next nav: {body_overflow}px"

    next_btn.click()
    expect(mobile_page.locator("#readerTitle")).to_have_text(second_item["title"], timeout=10_000)
    prev_btn = mobile_page.locator("#readerBody .reader-article-nav-btn.is-prev")
    expect(prev_btn).to_be_visible(timeout=10_000)
    prev_btn.scroll_into_view_if_needed()
    _assert_no_horizontal_overflow(mobile_page)


def test_mobile_latest_digest_bar_and_no_overflow(
    mobile_page: Page, base_url: str, site_data: dict
) -> None:
    _goto_mobile_home(mobile_page, base_url)
    items = site_data["items"]
    latest_date = max(i["date"] for i in items)
    latest_count = sum(1 for i in items if i["date"] == latest_date)
    latest_md = f"{int(latest_date[5:7])}/{int(latest_date[8:10])}"

    bar = mobile_page.locator("#mobileLatestDigest")
    btn = mobile_page.locator("#mobileLatestDigestBtn")
    expect(bar).to_be_visible()
    expect(btn).to_be_visible()
    expect(btn).to_contain_text(f"{latest_count} 則")
    assert btn.evaluate("el => el.getBoundingClientRect().height") >= 30
    _assert_no_horizontal_overflow(mobile_page)

    # Tapping filters to latest_date and hides the bar so it doesn't duplicate the active pill
    btn.click()
    expect(mobile_page.locator("article.card")).to_have_count(latest_count)
    expect(bar).to_be_hidden()
    expect(mobile_page.locator("#activePillsRow")).to_contain_text(f"日期：{latest_date}")
    _assert_no_horizontal_overflow(mobile_page)

    # Clearing the date pill brings the digest bar back
    mobile_page.locator('#activePillsRow button[data-clear-type="day"]').click()
    expect(bar).to_be_visible()
    expect(mobile_page.locator("article.card")).to_have_count(len(items))

    # Simulate today-synced updates state via route intercept
    mocked = dict(site_data)
    mocked["last_synced_at"] = f"{latest_date}T08:45:00+08:00"
    mobile_page.route(
        "**/data.json",
        lambda route: route.fulfill(
            content_type="application/json",
            body=__import__("json").dumps(mocked, ensure_ascii=False),
        ),
    )
    mobile_page.goto(base_url, wait_until="domcontentloaded")
    expect(bar).to_be_visible(timeout=10_000)
    expect(bar).to_have_class(re.compile(r"\bis-today\b"))
    expect(bar).to_contain_text(f"今日 {latest_md} 新上線")
    _assert_no_horizontal_overflow(mobile_page)
    mobile_page.unroute("**/data.json")


def test_mobile_reader_font_size_controls_no_overflow(
    mobile_page: Page, base_url: str, site_data: dict
) -> None:
    readable = [i for i in site_data["items"] if i.get("translation_path")]
    assert readable
    target_item = readable[0]

    mobile_page.goto(
        f"{base_url}/?item={target_item['id']}&view=reader",
        wait_until="domcontentloaded",
    )
    overlay = mobile_page.locator("#readerOverlay")
    expect(overlay).to_have_class(re.compile(r"\bopen\b"), timeout=10_000)

    body = mobile_page.locator("#readerBody")
    dec_btn = body.locator('button[data-reader-font-step="-1"]')
    reset_btn = body.locator("button[data-reader-font-reset]")
    inc_btn = body.locator('button[data-reader-font-step="1"]')
    expect(reset_btn).to_have_text("100%", timeout=10_000)
    assert inc_btn.evaluate("el => el.getBoundingClientRect().height") >= 36
    assert dec_btn.evaluate("el => el.getBoundingClientRect().height") >= 36
    _assert_no_horizontal_overflow(mobile_page)

    # Enlarge to max 125% and ensure zero horizontal overflow in document & readerBody
    inc_btn.click()
    inc_btn.click()
    expect(reset_btn).to_have_text("125%")
    expect(body).to_have_attribute("data-font-scale", "xl")
    _assert_no_horizontal_overflow(mobile_page)
    body_overflow = mobile_page.evaluate(
        "() => { const b = document.getElementById('readerBody'); return b ? b.scrollWidth - b.clientWidth : 0; }"
    )
    assert body_overflow <= 1, f"Reader body horizontal overflow at 125% font: {body_overflow}px"

    # Shrink to 90% and reset to 100%
    reset_btn.click()
    dec_btn.click()
    expect(reset_btn).to_have_text("90%")
    _assert_no_horizontal_overflow(mobile_page)
    reset_btn.click()
    expect(reset_btn).to_have_text("100%")
    mobile_page.evaluate("() => localStorage.removeItem('claude-changelog-reader-font')")


def test_mobile_content_badges_compact_and_filter_no_overflow(
    mobile_page: Page, base_url: str, site_data: dict
) -> None:
    _goto_mobile_home(mobile_page, base_url)
    items = site_data["items"]
    tr_count = sum(1 for i in items if i.get("translation_path"))
    assert tr_count > 0

    first_card = mobile_page.locator("article.card:has(.card-diagram-btn)").first
    diag_btn = first_card.locator(".card-diagram-btn")
    expect(diag_btn).to_be_visible()
    assert diag_btn.evaluate("el => el.getBoundingClientRect().height") >= 24
    # Desktop reader button and compact-only badge stay hidden in standard mobile view
    expect(first_card.locator(".card-reader-btn")).to_be_hidden()
    expect(first_card.locator(".card-compact-tr-badge")).to_be_hidden()
    _assert_no_horizontal_overflow(mobile_page)

    # Compact mobile mode surfaces the quick full-translation pill cleanly with no overflow
    mobile_page.locator('#viewModeSwitch button[data-view-mode="compact"]').click()
    compact_tr = first_card.locator(".card-compact-tr-badge")
    expect(compact_tr).to_be_visible()
    assert compact_tr.evaluate("el => el.getBoundingClientRect().height") >= 24
    _assert_no_horizontal_overflow(mobile_page)

    compact_tr.click()
    expect(mobile_page.locator("#readerOverlay")).to_have_class(re.compile(r"\bopen\b"))
    expect(mobile_page.locator("#readerBody")).not_to_have_text(re.compile(r"^\s*$"), timeout=10_000)
    mobile_page.locator("#readerBackBtn").click()
    expect(mobile_page.locator("#readerOverlay")).not_to_have_class(re.compile(r"\bopen\b"))

    # Filter bottom sheet filters by full translation and keeps zero overflow
    mobile_page.locator("#dockFilterBtn").click()
    tr_chip = mobile_page.locator('#contentChipWrap button[data-content="translation"]')
    expect(tr_chip).to_be_visible()
    tr_chip.click()
    mobile_page.locator("#applyFilterBtn").click()
    expect(mobile_page.locator("article.card")).to_have_count(tr_count)
    _assert_no_horizontal_overflow(mobile_page)

    mobile_page.locator("#clearFiltersBtn").click()
    expect(mobile_page.locator("article.card")).to_have_count(len(items))
    mobile_page.evaluate("() => localStorage.removeItem('claude-changelog-view-mode')")


def test_mobile_date_range_presets_no_overflow(
    mobile_page: Page, base_url: str, site_data: dict
) -> None:
    from datetime import date, timedelta

    _goto_mobile_home(mobile_page, base_url)
    items = site_data["items"]
    sync_date = date.fromisoformat(site_data["last_synced_at"][:10])
    latest_item_date = max(date.fromisoformat(i["date"]) for i in items)
    anchor = max(sync_date, latest_item_date)
    start_14 = (anchor - timedelta(days=13)).isoformat()
    end_14 = anchor.isoformat()
    cnt_14 = sum(1 for i in items if start_14 <= i["date"] <= end_14)

    mobile_page.locator("#dockFilterBtn").click()
    preset_wrap = mobile_page.locator("#datePresetWrap")
    expect(preset_wrap).to_be_visible()
    btn_14 = preset_wrap.locator('button[data-date-preset="14d"]')
    expect(btn_14).to_be_visible()
    assert btn_14.evaluate("el => el.getBoundingClientRect().height") >= 30
    _assert_no_horizontal_overflow(mobile_page)

    btn_14.click()
    expect(btn_14).to_have_attribute("aria-pressed", "true")
    expect(mobile_page.locator("#dateFromInput")).to_have_value(start_14)
    expect(mobile_page.locator("#dateToInput")).to_have_value(end_14)
    mobile_page.locator("#applyFilterBtn").click()

    expect(mobile_page.locator("article.card")).to_have_count(cnt_14)
    expect(mobile_page.locator("#mobileLatestDigest")).to_be_hidden()
    expect(mobile_page.locator("#activePillsRow")).to_contain_text("近 14 天")
    _assert_no_horizontal_overflow(mobile_page)

    mobile_page.locator("#clearFiltersBtn").click()
    expect(mobile_page.locator("article.card")).to_have_count(len(items))
    expect(mobile_page.locator("#mobileLatestDigest")).to_be_visible()
