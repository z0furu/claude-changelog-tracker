from __future__ import annotations

import re
from playwright.sync_api import Page, expect


def _goto_home(page: Page, base_url: str) -> None:
    page.goto(base_url, wait_until="domcontentloaded")
    expect(page.locator("article.card").first).to_be_visible(timeout=10_000)


def test_initial_render_and_hero_metrics(desktop_page: Page, base_url: str, site_data: dict) -> None:
    _goto_home(desktop_page, base_url)

    total = len(site_data["items"])
    expect(desktop_page.locator("#heroTotalCount")).to_have_text(str(total))
    expect(desktop_page.locator("article.card")).to_have_count(total)
    expect(desktop_page.locator("#timelineContainer .timeline-item, #timelineContainer button").first).to_be_visible()
    expect(desktop_page.locator("#cloudAuthBtn")).to_be_visible()
    expect(desktop_page.locator("#lastSyncedText")).not_to_be_empty()


def test_source_tabs_filtering(desktop_page: Page, base_url: str) -> None:
    _goto_home(desktop_page, base_url)
    initial_count = desktop_page.locator("article.card").count()
    assert initial_count > 0

    source_buttons = desktop_page.locator("#sourceBar button[data-source]")
    btn_count = source_buttons.count()
    assert btn_count >= 2

    tested_non_all = 0
    for i in range(btn_count):
        btn = source_buttons.nth(i)
        src = btn.get_attribute("data-source")
        if not src or src == "all":
            continue
        btn.click()
        expect(btn).to_have_attribute("aria-selected", "true")
        cards = desktop_page.locator("article.card")
        count = cards.count()
        if count > 0:
            tested_non_all += 1
            sample_count = min(count, 5)
            for j in range(sample_count):
                expect(cards.nth(j)).to_have_attribute("data-card-source", src)

    assert tested_non_all >= 2, "Expected at least 2 non-empty source tabs"

    # Switch back to all
    desktop_page.locator('#sourceBar button[data-source="all"]').click()
    expect(desktop_page.locator("article.card")).to_have_count(initial_count)


def test_search_and_empty_state_reset(desktop_page: Page, base_url: str, site_data: dict) -> None:
    _goto_home(desktop_page, base_url)
    total = len(site_data["items"])

    # Pick a distinctive keyword from the first item's title
    first_title = site_data["items"][0]["title"]
    keyword = first_title[:8].strip()
    search_input = desktop_page.locator("#searchInput")
    search_input.fill(keyword)

    expect(desktop_page.locator("#searchClearBtn")).to_be_visible()
    filtered_count = desktop_page.locator("article.card").count()
    assert 1 <= filtered_count <= total

    # Clear search restores full list
    desktop_page.locator("#searchClearBtn").click()
    expect(search_input).to_have_value("")
    expect(desktop_page.locator("article.card")).to_have_count(total)

    # Non-matching query shows empty state and reset button recovers
    search_input.fill("__no_such_changelog_entry_xyz_999__")
    expect(desktop_page.locator("article.card")).to_have_count(0)
    expect(desktop_page.locator("#emptyResetBtn")).to_be_visible()
    desktop_page.locator("#emptyResetBtn").click()
    expect(desktop_page.locator("article.card")).to_have_count(total)


def test_filter_panel_apply_and_reset(desktop_page: Page, base_url: str, site_data: dict) -> None:
    _goto_home(desktop_page, base_url)
    total = len(site_data["items"])

    desktop_page.locator("#filterToggleBtn").click()
    expect(desktop_page.locator("#filterPanel")).to_have_class(re.compile(r"\bopen\b"))

    # Select first available status chip
    first_status_chip = desktop_page.locator("#statusChipWrap button").first
    expect(first_status_chip).to_be_visible()
    first_status_chip.click()
    desktop_page.locator("#applyFilterBtn").click()

    expect(desktop_page.locator("#filterBadgeCount")).to_be_visible()
    expect(desktop_page.locator("#activePillsRow")).to_be_visible()
    assert desktop_page.locator("article.card").count() <= total

    # Clear filters via pill bar or panel reset
    clear_btn = desktop_page.locator("#clearFiltersBtn")
    if clear_btn.is_visible():
        clear_btn.click()
    else:
        desktop_page.locator("#filterToggleBtn").click()
        desktop_page.locator("#resetPanelFiltersBtn").click()
        desktop_page.locator("#applyFilterBtn").click()

    expect(desktop_page.locator("article.card")).to_have_count(total)


def test_view_mode_and_card_expand_collapse(desktop_page: Page, base_url: str) -> None:
    _goto_home(desktop_page, base_url)

    # Toggle view mode buttons
    mode_buttons = desktop_page.locator("#viewModeSwitch button[data-view-mode]")
    assert mode_buttons.count() >= 2
    for i in range(mode_buttons.count()):
        btn = mode_buttons.nth(i)
        btn.click()
        expect(btn).to_have_class(re.compile(r"\bactive\b"))

    # Single card header click toggles expanded state
    first_card = desktop_page.locator("article.card").first
    first_header = first_card.locator(".card-header")
    was_expanded = first_header.get_attribute("aria-expanded") == "true"
    first_header.click()
    expect(first_header).to_have_attribute("aria-expanded", "false" if was_expanded else "true")
    first_header.click()
    expect(first_header).to_have_attribute("aria-expanded", "true" if was_expanded else "false")

    # Expand all / collapse all toggle
    expand_all_btn = desktop_page.locator("#toggleExpandAllBtn")
    expand_all_btn.click()
    first_state_after = first_header.get_attribute("aria-expanded")
    expand_all_btn.click()
    expect(first_header).not_to_have_attribute("aria-expanded", first_state_after)


def test_favorites_toggle_filter_and_persistence(desktop_page: Page, base_url: str) -> None:
    _goto_home(desktop_page, base_url)

    first_card = desktop_page.locator("article.card").first
    fav_btn = first_card.locator(".fav-icon-btn")
    expect(fav_btn).to_have_attribute("aria-pressed", "false")

    # Add favorite
    fav_btn.click()
    expect(fav_btn).to_have_attribute("aria-pressed", "true")
    expect(desktop_page.locator("#favCountBadge")).to_have_text("1")

    # Filter to favorites only
    desktop_page.locator("#favoritesToggleBtn").click()
    expect(desktop_page.locator("article.card")).to_have_count(1)

    # Reload and verify persistence in localStorage
    desktop_page.reload(wait_until="domcontentloaded")
    expect(desktop_page.locator("article.card").first).to_be_visible(timeout=10_000)
    expect(desktop_page.locator("#favCountBadge")).to_have_text("1")

    # Remove favorite and confirm badge resets
    desktop_page.locator("article.card .fav-icon-btn.favorited").first.click()
    expect(desktop_page.locator("#favCountBadge")).to_have_text("0")


def test_show_empty_days_toggle_persists(desktop_page: Page, base_url: str) -> None:
    _goto_home(desktop_page, base_url)

    toggle = desktop_page.locator("#showEmptyDaysToggle")
    expect(toggle).to_be_checked()

    # Turn off and verify empty-day rows disappear
    desktop_page.locator('label[for="showEmptyDaysToggle"]').click()
    expect(toggle).not_to_be_checked()
    expect(desktop_page.locator("#timelineContainer .day-btn.empty-day")).to_have_count(0)

    # Reload: state should be restored from localStorage
    desktop_page.reload(wait_until="domcontentloaded")
    expect(desktop_page.locator("article.card").first).to_be_visible(timeout=10_000)
    expect(toggle).not_to_be_checked()
    expect(desktop_page.locator("#timelineContainer .day-btn.empty-day")).to_have_count(0)

    # Turn back on and verify persistence again
    desktop_page.locator('label[for="showEmptyDaysToggle"]').click()
    expect(toggle).to_be_checked()
    desktop_page.reload(wait_until="domcontentloaded")
    expect(desktop_page.locator("article.card").first).to_be_visible(timeout=10_000)
    expect(toggle).to_be_checked()


def test_translation_reader_opens_and_loads_markdown(desktop_page: Page, base_url: str) -> None:
    _goto_home(desktop_page, base_url)

    # Find first card with a translation reader button
    reader_card = desktop_page.locator("article.card:has([data-open-reader])").first
    expect(reader_card).to_be_attached()
    # Expand card so desktop CTA button is visible
    header = reader_card.locator(".card-header")
    if header.get_attribute("aria-expanded") != "true":
        header.click()

    open_btn = reader_card.locator(".open-reader-btn").first
    expect(open_btn).to_be_visible()
    open_btn.click()

    overlay = desktop_page.locator("#readerOverlay")
    expect(overlay).to_have_class(re.compile(r"\bopen\b"))
    expect(desktop_page.locator("#readerTitle")).not_to_be_empty()
    # Wait for markdown to render into #readerBody
    expect(desktop_page.locator("#readerBody")).not_to_have_text(re.compile(r"^\s*$"), timeout=10_000)
    body_text = desktop_page.locator("#readerBody").inner_text()
    assert len(body_text.strip()) > 80, "Reader body should contain full translated content"
    assert "載入失敗" not in body_text

    # Close via close button
    desktop_page.locator("#closeReaderBtn").click()
    expect(overlay).not_to_have_class(re.compile(r"\bopen\b"))


def test_diagram_lightbox_opens_and_zooms(desktop_page: Page, base_url: str) -> None:
    _goto_home(desktop_page, base_url)

    diagram_card = desktop_page.locator("article.card:has(.diagram-img-btn)").first
    expect(diagram_card).to_be_attached()
    header = diagram_card.locator(".card-header")
    if header.get_attribute("aria-expanded") != "true":
        header.click()

    zoom_btn = diagram_card.locator(".diagram-img-btn").first
    expect(zoom_btn).to_be_visible()
    zoom_btn.click()

    lightbox = desktop_page.locator("#lightboxOverlay")
    expect(lightbox).to_have_class(re.compile(r"\bopen\b"))
    img = desktop_page.locator("#lightboxImg")
    expect(img).to_be_visible()
    # Verify SVG/image actually loaded
    desktop_page.wait_for_function(
        "() => { const i = document.getElementById('lightboxImg'); return i && i.complete && i.naturalWidth > 0; }",
        timeout=10_000,
    )

    desktop_page.locator("#lightboxZoomInBtn").click()
    desktop_page.locator("#lightboxZoomResetBtn").click()
    desktop_page.locator("#closeLightboxBtn").click()
    expect(lightbox).not_to_have_class(re.compile(r"\bopen\b"))


def test_theme_toggle_and_persistence(desktop_page: Page, base_url: str) -> None:
    _goto_home(desktop_page, base_url)
    html = desktop_page.locator("html")
    initial_theme = html.get_attribute("data-theme") or "light"

    desktop_page.locator("#themeToggleBtn").click()
    toggled_theme = html.get_attribute("data-theme")
    assert toggled_theme != initial_theme

    desktop_page.reload(wait_until="domcontentloaded")
    expect(desktop_page.locator("article.card").first).to_be_visible(timeout=10_000)
    assert desktop_page.locator("html").get_attribute("data-theme") == toggled_theme


def test_shared_item_deep_link(desktop_page: Page, base_url: str, site_data: dict) -> None:
    target_id = site_data["items"][0]["id"]
    total = len(site_data["items"])

    desktop_page.goto(f"{base_url}/?item={target_id}", wait_until="domcontentloaded")
    expect(desktop_page.locator("#exitSharedViewBtn")).to_be_visible(timeout=10_000)
    expect(desktop_page.locator("article.card")).to_have_count(1)
    expect(desktop_page.locator("article.card").first).to_have_attribute("data-card-id", target_id)

    desktop_page.locator("#exitSharedViewBtn").click()
    expect(desktop_page.locator("article.card")).to_have_count(total)


def test_desktop_sidebar_collapse_and_expand(desktop_page: Page, base_url: str) -> None:
    _goto_home(desktop_page, base_url)

    desktop_page.locator("#collapseDesktopSidebarBtn").click()
    expect(desktop_page.locator("#expandDesktopSidebarBtn")).to_be_visible()

    desktop_page.locator("#expandDesktopSidebarBtn").click()
    expect(desktop_page.locator("#sidebar")).to_be_visible()


def test_dark_mode_diagram_softening_and_orig_toggle(desktop_page: Page, base_url: str) -> None:
    _goto_home(desktop_page, base_url)
    expect(desktop_page.locator("html")).to_have_attribute("data-theme", "dark")

    diagram_card = desktop_page.locator("article.card:has(.diagram-img-btn)").first
    header = diagram_card.locator(".card-header")
    if header.get_attribute("aria-expanded") != "true":
        header.click()

    diagram_img = diagram_card.locator(".diagram-img-btn img").first
    expect(diagram_img).to_be_visible()
    card_filter = diagram_img.evaluate("el => getComputedStyle(el).filter")
    assert "brightness(" in card_filter, f"Expected dark-mode softening filter, got: {card_filter!r}"

    # Open lightbox and verify original-color toggle + persistence
    diagram_card.locator(".diagram-img-btn").first.click()
    color_btn = desktop_page.locator("#lightboxColorBtn")
    expect(color_btn).to_be_visible()
    expect(color_btn).to_have_attribute("aria-pressed", "false")
    lb_filter_dim = desktop_page.locator("#lightboxImg").evaluate("el => getComputedStyle(el).filter")
    assert "brightness(" in lb_filter_dim

    color_btn.click()
    expect(color_btn).to_have_attribute("aria-pressed", "true")
    expect(desktop_page.locator("#lightboxOverlay")).to_have_class(re.compile(r"\borig-color\b"))
    expect(desktop_page.locator("#lightboxImg")).to_have_css("filter", "none")

    # Reload and confirm preference persisted
    desktop_page.reload(wait_until="domcontentloaded")
    expect(desktop_page.locator("article.card").first).to_be_visible(timeout=10_000)
    expect(desktop_page.locator("#lightboxOverlay")).to_have_class(re.compile(r"\borig-color\b"))

    # Light mode should hide #lightboxColorBtn and remove softening filter on cards
    desktop_page.locator("#themeToggleBtn").click()
    expect(desktop_page.locator("html")).to_have_attribute("data-theme", "light")
    light_card_img = desktop_page.locator("article.card:has(.diagram-img-btn)").first
    if light_card_img.locator(".card-header").get_attribute("aria-expanded") != "true":
        light_card_img.locator(".card-header").click()
    expect(light_card_img.locator(".diagram-img-btn img").first).to_have_css("filter", "none")
    expect(color_btn).to_be_hidden()


def test_search_highlights_match_hints_and_ime_guard(
    desktop_page: Page, base_url: str, site_data: dict
) -> None:
    _goto_home(desktop_page, base_url)
    total = len(site_data["items"])
    search_input = desktop_page.locator("#searchInput")

    # Title/summary matches render <mark class="search-mark">
    first_title = site_data["items"][0]["title"]
    keyword = first_title[:6].strip()
    search_input.fill(keyword)
    marks = desktop_page.locator("article.card mark.search-mark")
    expect(marks.first).to_be_visible()
    assert keyword.lower() in marks.first.inner_text().lower()

    # Regex metacharacters in search query should not break highlighting
    search_input.fill("v2.1.")
    expect(desktop_page.locator("article.card mark.search-mark").first).to_be_visible()

    # Term matching only outside title/summary reveals .card-match-hint on collapsed card
    hidden_query = None
    hidden_card_id = None
    for item in site_data["items"]:
        title_l = item.get("title", "").lower()
        summary_l = item.get("summary", "").lower()
        for tag in item.get("tags", []):
            tag_l = tag.lower()
            if len(tag_l) >= 4 and tag_l not in title_l and tag_l not in summary_l:
                hidden_query = tag
                hidden_card_id = item["id"]
                break
        if hidden_query:
            break

    if hidden_query and hidden_card_id:
        search_input.fill(hidden_query)
        target_card = desktop_page.locator(f'article.card[data-card-id="{hidden_card_id}"]')
        expect(target_card).to_be_visible()
        if target_card.locator(".card-header").get_attribute("aria-expanded") == "true":
            target_card.locator(".card-header").click()
        expect(target_card.locator(".card-match-hint")).to_be_visible()
        expect(target_card.locator(".card-match-hint")).to_contain_text("標籤")
        # Expanding hides hint and highlights matching tag pill
        target_card.locator(".card-header").click()
        expect(target_card.locator(".card-match-hint")).to_be_hidden()
        expect(target_card.locator(".tag-pill.tag-match").first).to_be_visible()

    # Clear removes all search highlights and hints
    desktop_page.locator("#searchClearBtn").click()
    expect(desktop_page.locator("mark.search-mark")).to_have_count(0)
    expect(desktop_page.locator(".card-match-hint")).to_have_count(0)
    expect(desktop_page.locator("article.card")).to_have_count(total)

    # IME compositionstart -> input does not filter until compositionend
    search_input.evaluate(
        """el => {
            el.dispatchEvent(new CompositionEvent('compositionstart', { bubbles: true }));
            el.value = '__ime_partial_xyz_999__';
            el.dispatchEvent(new InputEvent('input', { bubbles: true, isComposing: true }));
        }"""
    )
    expect(desktop_page.locator("article.card")).to_have_count(total)

    search_input.evaluate(
        """el => {
            el.dispatchEvent(new CompositionEvent('compositionend', { bubbles: true, data: el.value }));
        }"""
    )
    expect(desktop_page.locator("article.card")).to_have_count(0)
    desktop_page.locator("#emptyResetBtn").click()
    expect(desktop_page.locator("article.card")).to_have_count(total)


def test_reader_toc_and_reading_time(
    desktop_page: Page, base_url: str, site_data: dict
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

    desktop_page.goto(
        f"{base_url}/?item={target_item['id']}&view=reader",
        wait_until="domcontentloaded",
    )
    overlay = desktop_page.locator("#readerOverlay")
    expect(overlay).to_have_class(re.compile(r"\bopen\b"), timeout=10_000)

    # Estimated reading time appears in reader metadata
    expect(desktop_page.locator("#readerMeta .reader-reading-time")).to_have_text(
        re.compile(r"^約\s*\d+\s*分鐘閱讀$"), timeout=10_000
    )

    # Collapsible chapter TOC starts collapsed and expands on summary click
    toc = desktop_page.locator("#readerToc")
    expect(toc).to_be_visible()
    assert toc.get_attribute("open") is None

    toc.locator("summary").click()
    expect(toc).to_have_attribute("open", "")
    toc_links = toc.locator("a[data-reader-jump]")
    link_count = toc_links.count()
    assert link_count >= 4

    # Jumping to the last chapter scrolls #readerBody, focuses the heading, and preserves URL
    last_link = toc_links.nth(link_count - 1)
    target_sec_id = last_link.get_attribute("data-reader-jump")
    assert target_sec_id
    last_link.click()
    expect(desktop_page.locator(f"#readerBody #{target_sec_id}")).to_be_focused()
    desktop_page.wait_for_function(
        "() => { const b = document.getElementById('readerBody'); return b && b.scrollTop > 20; }",
        timeout=5_000,
    )
    assert "#reader-sec-" not in desktop_page.url

    # Back-to-top button returns scroll position to top and focuses TOC summary
    back_top_btn = desktop_page.locator("#readerBody .reader-back-top-btn")
    expect(back_top_btn).to_be_visible()
    back_top_btn.click()
    desktop_page.wait_for_function(
        "() => { const b = document.getElementById('readerBody'); return b && b.scrollTop <= 2; }",
        timeout=5_000,
    )
    expect(toc.locator("summary")).to_be_focused()

    desktop_page.locator("#closeReaderBtn").click()
    expect(overlay).not_to_have_class(re.compile(r"\bopen\b"))


def test_reader_code_block_labels_and_copy(
    desktop_page: Page, base_url: str, site_data: dict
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
        if "```prompt" in text and "```shell" in text:
            target_item = item
            break

    assert target_item is not None, "Expected at least one guide with prompt and shell blocks"

    desktop_page.goto(
        f"{base_url}/?item={target_item['id']}&view=reader",
        wait_until="domcontentloaded",
    )
    overlay = desktop_page.locator("#readerOverlay")
    expect(overlay).to_have_class(re.compile(r"\bopen\b"), timeout=10_000)

    prompt_block = desktop_page.locator('.reader-code-block[data-code-kind="prompt"]').first
    shell_block = desktop_page.locator('.reader-code-block[data-code-lang="shell"]').first
    expect(prompt_block.locator(".reader-code-lang")).to_have_text("Prompt", timeout=10_000)
    expect(shell_block.locator(".reader-code-lang")).to_have_text("Shell")
    expect(prompt_block.locator("pre")).to_have_css("white-space", "pre-wrap")
    expect(shell_block.locator("pre")).to_have_css("white-space", "pre")

    expected_text = prompt_block.locator("pre code").text_content()
    assert expected_text and expected_text.strip()

    # Capture copied text via Clipboard API stub so test is deterministic in headless mode
    desktop_page.evaluate(
        """() => {
            window.__copiedCodeText = null;
            Object.defineProperty(navigator, 'clipboard', {
                configurable: true,
                value: {
                    writeText: async (txt) => { window.__copiedCodeText = txt; }
                }
            });
        }"""
    )

    copy_btn = prompt_block.locator("button[data-copy-code]")
    copy_btn.click()
    expect(copy_btn).to_have_class(re.compile(r"\bis-copied\b"))
    expect(copy_btn.locator(".reader-code-copy-label")).to_have_text("已複製")
    expect(desktop_page.locator("#toastBanner")).to_contain_text("已複製 Prompt 內容")
    copied = desktop_page.evaluate("() => window.__copiedCodeText")
    assert copied == expected_text

    # Button resets after the confirmation window
    expect(copy_btn).not_to_have_class(re.compile(r"\bis-copied\b"), timeout=4_000)
    expect(copy_btn.locator(".reader-code-copy-label")).to_have_text("複製")

    desktop_page.locator("#closeReaderBtn").click()
    expect(overlay).not_to_have_class(re.compile(r"\bopen\b"))


def test_desktop_back_to_top_date_pill(
    desktop_page: Page, base_url: str, site_data: dict
) -> None:
    _goto_home(desktop_page, base_url)
    btn = desktop_page.locator("#backToTopBtn")
    date_label = desktop_page.locator("#backToTopDate")

    # Hidden near top of page (and skipped by keyboard focus via visibility: hidden)
    expect(btn).not_to_have_class(re.compile(r"\bvisible\b"))
    expect(btn).to_have_css("visibility", "hidden")

    # Wait until at least two date sections exist and scroll to the second date section
    sections = desktop_page.locator("section.date-section[data-section-date]")
    assert sections.count() >= 2, "Expected at least 2 date sections"
    target_date = sections.nth(1).get_attribute("data-section-date")
    assert target_date

    desktop_page.evaluate(
        """(date) => {
            const sec = document.querySelector(`section.date-section[data-section-date="${date}"]`);
            if (sec) window.scrollTo({ top: sec.offsetTop - 90, behavior: 'auto' });
        }""",
        target_date,
    )
    expect(btn).to_have_class(re.compile(r"\bvisible\b"), timeout=5_000)
    expect(btn).to_have_css("visibility", "visible")
    expect(date_label).to_have_text(target_date)

    # Opening reader modal marks .shell (containing #backToTopBtn) as inert
    reader_card = desktop_page.locator("article.card:has([data-open-reader])").first
    if reader_card.locator(".card-header").get_attribute("aria-expanded") != "true":
        reader_card.locator(".card-header").click()
    desktop_page.evaluate(
        """() => {
            const sec = document.querySelectorAll('section.date-section[data-section-date]')[1];
            if (sec) window.scrollTo({ top: sec.offsetTop - 90, behavior: 'auto' });
        }"""
    )
    expect(btn).to_have_class(re.compile(r"\bvisible\b"))

    # Keyboard-free click returns to top and hides button
    btn.click()
    desktop_page.wait_for_function("() => window.scrollY <= 5", timeout=5_000)
    expect(btn).not_to_have_class(re.compile(r"\bvisible\b"))

    # Verify inert propagation when modal opens while scrolled
    desktop_page.evaluate("() => window.scrollTo({ top: 900, behavior: 'auto' })")
    expect(btn).to_have_class(re.compile(r"\bvisible\b"))
    desktop_page.evaluate("() => window.scrollTo({ top: 0, behavior: 'auto' })")
    first_reader_btn = reader_card.locator(".open-reader-btn").first
    first_reader_btn.click()
    expect(desktop_page.locator("#readerOverlay")).to_have_class(re.compile(r"\bopen\b"))
    assert desktop_page.evaluate("() => document.querySelector('.shell').inert === true")
    desktop_page.locator("#closeReaderBtn").click()
    expect(desktop_page.locator("#readerOverlay")).not_to_have_class(re.compile(r"\bopen\b"))
    assert desktop_page.evaluate("() => document.querySelector('.shell').inert === false")


def test_reader_prev_next_article_navigation(
    desktop_page: Page, base_url: str, site_data: dict
) -> None:
    translated = [i for i in site_data["items"] if i.get("translation_path")]
    assert len(translated) >= 2, "Expected at least 2 translated guides"
    first_item, second_item = translated[0], translated[1]

    # Open the newest translated guide via shared deep link
    desktop_page.goto(
        f"{base_url}/?item={first_item['id']}&view=reader",
        wait_until="domcontentloaded",
    )
    overlay = desktop_page.locator("#readerOverlay")
    expect(overlay).to_have_class(re.compile(r"\bopen\b"), timeout=10_000)
    expect(desktop_page.locator("#readerTitle")).to_have_text(first_item["title"])

    # First (newest) guide has no prev button, shows total position and next button
    nav = desktop_page.locator("#readerBody .reader-article-nav")
    expect(nav).to_be_visible(timeout=10_000)
    expect(desktop_page.locator("#readerBody .reader-article-pos")).to_have_text(
        f"第 1 / {len(translated)} 篇翻譯文章"
    )
    expect(nav.locator(".reader-article-nav-btn.is-prev")).to_have_count(0)
    next_btn = nav.locator(".reader-article-nav-btn.is-next")
    expect(next_btn).to_be_visible()
    expect(next_btn).to_contain_text(second_item["title"])

    # Navigate to the next guide (replaces URL instead of stacking history, moves focus to title)
    next_btn.click()
    expect(desktop_page.locator("#readerTitle")).to_have_text(second_item["title"], timeout=10_000)
    expect(desktop_page.locator("#readerTitle")).to_be_focused()
    assert f"item={second_item['id']}" in desktop_page.url
    assert "view=reader" in desktop_page.url
    expect(desktop_page.locator("#readerBody .reader-article-pos")).to_have_text(
        f"第 2 / {len(translated)} 篇翻譯文章"
    )
    expect(desktop_page.locator("#readerBody .reader-article-nav-btn.is-prev")).to_contain_text(
        first_item["title"]
    )
    desktop_page.wait_for_function(
        "() => { const b = document.getElementById('readerBody'); return b && b.scrollTop <= 2; }",
        timeout=5_000,
    )

    # Closing exits shared single-item mode so the full feed is restored
    desktop_page.locator("#closeReaderBtn").click()
    expect(overlay).not_to_have_class(re.compile(r"\bopen\b"))
    expect(desktop_page.locator("article.card")).to_have_count(len(site_data["items"]))


def test_desktop_hero_latest_digest_pill(
    desktop_page: Page, base_url: str, site_data: dict
) -> None:
    _goto_home(desktop_page, base_url)
    items = site_data["items"]
    latest_date = max(i["date"] for i in items)
    latest_count = sum(1 for i in items if i["date"] == latest_date)
    sync_date = (site_data.get("last_synced_at") or "")[:10]
    latest_md = f"{int(latest_date[5:7])}/{int(latest_date[8:10])}"

    pill = desktop_page.locator("#heroLatestBtn")
    expect(pill).to_be_visible()
    expect(desktop_page.locator("#mobileLatestDigest")).to_be_hidden()
    expect(pill).to_have_attribute("aria-pressed", "false")
    if sync_date == latest_date:
        expect(pill).to_have_class(re.compile(r"\bis-today\b"))
        expect(pill).to_contain_text(f"新上線 {latest_count} 則")
    elif sync_date > latest_date:
        expect(pill).to_contain_text("無新更新")
        expect(pill).to_contain_text(latest_md)
        expect(pill).to_contain_text(f"{latest_count} 則")
    else:
        expect(pill).to_contain_text(latest_md)
        expect(pill).to_contain_text(f"{latest_count} 則")

    # Switch to another source tab, then click the pill: resets source & filters to latest_date
    desktop_page.locator('#sourceBar button[data-source="claude-code-changelog"]').click()
    pill.click()
    expect(pill).to_have_attribute("aria-pressed", "true")
    expect(desktop_page.locator("article.card")).to_have_count(latest_count)
    expect(desktop_page.locator("#activePillsRow")).to_contain_text(f"日期：{latest_date}")

    # Clicking again toggles back to all items
    pill.click()
    expect(pill).to_have_attribute("aria-pressed", "false")
    expect(desktop_page.locator("article.card")).to_have_count(len(items))

    # Simulate today-synced updates via route intercept to verify .is-today state
    mocked = dict(site_data)
    mocked["last_synced_at"] = f"{latest_date}T08:45:00+08:00"
    desktop_page.route(
        "**/data.json",
        lambda route: route.fulfill(
            content_type="application/json",
            body=__import__("json").dumps(mocked, ensure_ascii=False),
        ),
    )
    desktop_page.goto(base_url, wait_until="domcontentloaded")
    expect(pill).to_be_visible(timeout=10_000)
    expect(pill).to_have_class(re.compile(r"\bis-today\b"))
    expect(pill).to_contain_text(f"今日 {latest_md} 新上線 {latest_count} 則")
    desktop_page.unroute("**/data.json")


def test_reader_font_size_controls_and_persistence(
    desktop_page: Page, base_url: str, site_data: dict
) -> None:
    readable = [i for i in site_data["items"] if i.get("translation_path")]
    assert len(readable) >= 2
    first_item, second_item = readable[0], readable[1]

    desktop_page.goto(
        f"{base_url}/?item={first_item['id']}&view=reader",
        wait_until="domcontentloaded",
    )
    overlay = desktop_page.locator("#readerOverlay")
    expect(overlay).to_have_class(re.compile(r"\bopen\b"), timeout=10_000)

    body = desktop_page.locator("#readerBody")
    dec_btn = body.locator('button[data-reader-font-step="-1"]')
    reset_btn = body.locator("button[data-reader-font-reset]")
    inc_btn = body.locator('button[data-reader-font-step="1"]')
    expect(reset_btn).to_have_text("100%", timeout=10_000)
    expect(body).to_have_attribute("data-font-scale", "md")
    base_size = body.locator("p").first.evaluate("el => parseFloat(getComputedStyle(el).fontSize)")
    assert base_size > 12

    # Step up twice: 100% -> 112% -> 125% (max boundary keeps focus via aria-disabled)
    inc_btn.click()
    expect(reset_btn).to_have_text("112%")
    expect(reset_btn).to_have_class(re.compile(r"\bis-custom\b"))
    expect(body).to_have_attribute("data-font-scale", "lg")
    lg_size = body.locator("p").first.evaluate("el => parseFloat(getComputedStyle(el).fontSize)")
    assert lg_size > base_size + 1.0

    inc_btn.focus()
    desktop_page.keyboard.press("Enter")
    expect(reset_btn).to_have_text("125%")
    expect(inc_btn).to_have_attribute("aria-disabled", "true")
    expect(inc_btn).to_be_focused()
    xl_size = body.locator("p").first.evaluate("el => parseFloat(getComputedStyle(el).fontSize)")
    assert xl_size > lg_size + 1.0
    assert (
        desktop_page.evaluate("() => localStorage.getItem('claude-changelog-reader-font')")
        == "xl"
    )

    # Next article retains chosen font size
    body.locator(".reader-article-nav-btn.is-next").click()
    expect(desktop_page.locator("#readerTitle")).to_have_text(second_item["title"], timeout=10_000)
    expect(body).to_have_attribute("data-font-scale", "xl")
    expect(reset_btn).to_have_text("125%")

    # Reload persists chosen font size
    desktop_page.reload(wait_until="domcontentloaded")
    expect(overlay).to_have_class(re.compile(r"\bopen\b"), timeout=10_000)
    expect(body).to_have_attribute("data-font-scale", "xl")
    expect(reset_btn).to_have_text("125%")

    # Reset button returns to 100%
    reset_btn.click()
    expect(reset_btn).to_have_text("100%")
    expect(body).to_have_attribute("data-font-scale", "md")
    expect(reset_btn).not_to_have_class(re.compile(r"\bis-custom\b"))

    # Step down to min 90%
    dec_btn.click()
    expect(reset_btn).to_have_text("90%")
    expect(dec_btn).to_have_attribute("aria-disabled", "true")
    sm_size = body.locator("p").first.evaluate("el => parseFloat(getComputedStyle(el).fontSize)")
    assert sm_size < base_size - 0.8

    # Restore default and clear preference
    reset_btn.click()
    expect(reset_btn).to_have_text("100%")
    desktop_page.locator("#closeReaderBtn").click()
    desktop_page.evaluate("() => localStorage.removeItem('claude-changelog-reader-font')")


def test_content_badges_quick_actions_and_filter(
    desktop_page: Page, base_url: str, site_data: dict
) -> None:
    _goto_home(desktop_page, base_url)
    items = site_data["items"]
    tr_count = sum(1 for i in items if i.get("translation_path"))
    diag_count = sum(1 for i in items if i.get("diagram"))
    assert tr_count > 0 and diag_count > 0

    # Collapse the first card if auto-expanded so we verify quick actions on a collapsed card
    first_tr_card = desktop_page.locator("article.card:has(.card-reader-btn)").first
    first_header = first_tr_card.locator(".card-header")
    if first_header.get_attribute("aria-expanded") == "true":
        first_header.click()
    expect(first_header).to_have_attribute("aria-expanded", "false")

    # Quick diagram button opens lightbox directly without expanding the card
    diag_btn = first_tr_card.locator(".card-diagram-btn")
    expect(diag_btn).to_be_visible()
    diag_btn.click()
    expect(desktop_page.locator("#lightboxOverlay")).to_have_class(re.compile(r"\bopen\b"))
    desktop_page.locator("#closeLightboxBtn").click()
    expect(desktop_page.locator("#lightboxOverlay")).not_to_have_class(re.compile(r"\bopen\b"))
    expect(first_header).to_have_attribute("aria-expanded", "false")

    # Quick reader button opens full translation directly without expanding the card
    reader_btn = first_tr_card.locator(".card-reader-btn")
    expect(reader_btn).to_be_visible()
    reader_btn.click()
    expect(desktop_page.locator("#readerOverlay")).to_have_class(re.compile(r"\bopen\b"))
    expect(desktop_page.locator("#readerBody")).not_to_have_text(re.compile(r"^\s*$"), timeout=10_000)
    desktop_page.locator("#closeReaderBtn").click()
    expect(desktop_page.locator("#readerOverlay")).not_to_have_class(re.compile(r"\bopen\b"))
    expect(first_header).to_have_attribute("aria-expanded", "false")

    # Content format filter chips in #filterPanel
    desktop_page.locator("#filterToggleBtn").click()
    group = desktop_page.locator("#contentFilterGroup")
    expect(group).to_be_visible()
    tr_chip = desktop_page.locator('#contentChipWrap button[data-content="translation"]')
    diag_chip = desktop_page.locator('#contentChipWrap button[data-content="diagram"]')
    expect(tr_chip).to_contain_text(str(tr_count))
    expect(diag_chip).to_contain_text(str(diag_count))

    tr_chip.click()
    expect(tr_chip).to_have_attribute("aria-pressed", "true")
    desktop_page.locator("#applyFilterBtn").click()
    expect(desktop_page.locator("article.card")).to_have_count(tr_count)
    expect(desktop_page.locator("#filterBadgeCount")).to_have_text("1")
    expect(desktop_page.locator("#activePillsRow")).to_contain_text("含繁中全譯")

    # Removing the active pill restores full list
    desktop_page.locator('#activePillsRow button[data-clear-type="content"]').click()
    expect(desktop_page.locator("article.card")).to_have_count(len(items))

    # On a source without translations/diagrams, the content filter group hides automatically
    no_content_src = next(
        (
            src
            for src in ("claude-changelog", "claude-code-changelog", "claude-code-docs")
            if not any(
                (i.get("source") or "claude-changelog") == src
                and (i.get("translation_path") or i.get("diagram"))
                for i in items
            )
        ),
        None,
    )
    if no_content_src:
        desktop_page.locator(f'#sourceBar button[data-source="{no_content_src}"]').click()
        desktop_page.locator("#filterToggleBtn").click()
        expect(group).to_be_hidden()
        desktop_page.locator("#closeFilterBtn").click()
        desktop_page.locator('#sourceBar button[data-source="all"]').click()


def test_date_range_presets_and_reversed_swap(
    desktop_page: Page, base_url: str, site_data: dict
) -> None:
    from datetime import date, timedelta

    _goto_home(desktop_page, base_url)
    items = site_data["items"]
    sync_date = date.fromisoformat(site_data["last_synced_at"][:10])
    latest_item_date = max(date.fromisoformat(i["date"]) for i in items)
    anchor = max(sync_date, latest_item_date)

    desktop_page.locator("#filterToggleBtn").click()
    preset_wrap = desktop_page.locator("#datePresetWrap")
    expect(preset_wrap).to_be_visible()

    expected_counts = {}
    for days in (7, 14, 30, 90):
        start = (anchor - timedelta(days=days - 1)).isoformat()
        end = anchor.isoformat()
        cnt = sum(1 for i in items if start <= i["date"] <= end)
        expected_counts[f"{days}d"] = (start, end, cnt)
        btn = preset_wrap.locator(f'button[data-date-preset="{days}d"]')
        expect(btn).to_be_visible()
        expect(btn).to_have_attribute("aria-pressed", "false")
        expect(btn.locator(".chip-count")).to_have_text(str(cnt))

    # Select 7d preset: syncs date inputs, keeps focus, updates active pill and results
    start_7, end_7, cnt_7 = expected_counts["7d"]
    btn_7 = preset_wrap.locator('button[data-date-preset="7d"]')
    btn_7.click()
    expect(btn_7).to_have_attribute("aria-pressed", "true")
    expect(btn_7).to_be_focused()
    expect(desktop_page.locator("#dateFromInput")).to_have_value(start_7)
    expect(desktop_page.locator("#dateToInput")).to_have_value(end_7)
    desktop_page.locator("#applyFilterBtn").click()
    expect(desktop_page.locator("article.card")).to_have_count(cnt_7)
    expect(desktop_page.locator("#filterBadgeCount")).to_have_text("1")
    expect(desktop_page.locator("#activePillsRow")).to_contain_text("近 7 天")

    # Counts update dynamically when switching source scope
    cc_src = "claude-code-changelog"
    cc_cnt_30 = sum(
        1
        for i in items
        if (i.get("source") or "claude-changelog") == cc_src
        and expected_counts["30d"][0] <= i["date"] <= expected_counts["30d"][1]
    )
    desktop_page.locator(f'#sourceBar button[data-source="{cc_src}"]').click()
    desktop_page.locator("#filterToggleBtn").click()
    expect(
        preset_wrap.locator('button[data-date-preset="30d"] .chip-count')
    ).to_have_text(str(cc_cnt_30))

    # Clicking the active preset again toggles it off
    desktop_page.locator('#sourceBar button[data-source="all"]').click()
    btn_7 = preset_wrap.locator('button[data-date-preset="7d"]')
    if not btn_7.is_visible():
        desktop_page.locator("#filterToggleBtn").click()
    expect(btn_7).to_have_attribute("aria-pressed", "true")
    btn_7.click()
    expect(btn_7).to_have_attribute("aria-pressed", "false")
    expect(desktop_page.locator("#dateFromInput")).to_have_value("")
    expect(desktop_page.locator("#dateToInput")).to_have_value("")

    # Reversed manual dates auto-swap and notify via toast instead of returning empty
    earlier = (anchor - timedelta(days=20)).isoformat()
    later = (anchor - timedelta(days=2)).isoformat()
    expected_custom = sum(1 for i in items if earlier <= i["date"] <= later)
    desktop_page.locator("#dateFromInput").fill(later)
    desktop_page.locator("#dateToInput").fill(earlier)
    expect(desktop_page.locator("#dateFromInput")).to_have_value(earlier)
    expect(desktop_page.locator("#dateToInput")).to_have_value(later)
    expect(desktop_page.locator("#toastBanner")).to_contain_text("已自動對調區間")
    desktop_page.locator("#applyFilterBtn").click()
    expect(desktop_page.locator("article.card")).to_have_count(expected_custom)
    expect(desktop_page.locator("#activePillsRow")).to_contain_text(f"{earlier} ~ {later}")

    desktop_page.locator("#clearFiltersBtn").click()
    expect(desktop_page.locator("article.card")).to_have_count(len(items))
