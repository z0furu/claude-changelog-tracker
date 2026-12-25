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
