# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Primary:** the site owner, a Traditional Chinese–speaking developer who uses Claude and Claude Code daily and wants to keep up with every official change without reading five English sources.
- **Secondary:** the Traditional Chinese developer community, who use the public site the same way.
- Usage splits about evenly between two situations: a quick phone check of today's updates after the daily Telegram notification, and desktop sessions that review, search, and filter past updates.

## Product Purpose

Claude × AI 開發脈動（Claude × AI 日誌）collects five official Anthropic sources every day and curates standout AI engineering talks, workflows, and essays in Traditional Chinese: the claude.com changelog and RSS, Claude Code releases, new Claude Code Docs pages, claude.dev tutorials, claude.com/resources (Articles, Guides, Webinars), and selected AI developer perspectives. Each item gets an in-depth summary, a full Traditional Chinese translation, and a 「一張圖看懂」 SVG diagram.

Success means a reader can find out what changed today, and what it means for them, in under a minute, and can find any past change again fast.

## Positioning

It is the one place that combines all five official sources and translates each item in full into Traditional Chinese, not just a short summary. The pipeline is automated and costs $0 in API fees: the local Claude Pro CLI generates the content, GitHub Pages hosts it, and a Telegram bot sends the notifications.

## Operating Context

- A macOS `launchd` job runs `scripts/run_local_sync.sh` every day at 08:45. It updates `data.json` and pushes to `main`, which triggers the GitHub Actions deploy to GitHub Pages.
- When there are new items, a Telegram notification links readers to the site.
- Readers move between a date timeline, source tabs, search, tag filters, a full-text reader, a diagram lightbox, and share links.

## Capabilities and Constraints

- A single static `index.html` with plain HTML, CSS, and JS and no build step. Data comes from `data.json`, and translated guides live in `guides/`.
- Light and dark themes. Responsive across desktop and mobile.
- Every front-end change must pass `.venv/bin/pytest` (data integrity plus Playwright E2E on desktop and mobile) before deploy.
- All content is in Traditional Chinese (zh-TW). Product names and English terms from the original sources stay in English.

## Brand Commitments

- Name: 「Claude × AI 開發脈動」 / Claude × AI 日誌 (short name 「Claude 日誌」).
- This is an unofficial tracker. It always links back to the original source (「原文 ↗」) and must not present itself as Anthropic.

## Evidence on Hand

- Real content: `data.json` items, `guides/*.md` translations, and `assets/diagrams/` SVGs.
- Hero image: `assets/hero-cover.jpg`. App icons: `assets/icons/`.
- No testimonials, usage metrics, or press. Do not invent any.

## Product Principles

1. Faithful to the source: translations and summaries never add claims the official source doesn't make, and every item links to its original.
2. Today first, history always: the latest updates are seen first, and any past change can be found with search and filters.
3. Readable in Traditional Chinese on any screen: long-form zh-TW reading comfort comes before decoration.
4. Fully automated and zero-cost to run: no change may require paid APIs or manual daily work.

## Accessibility & Inclusion

Target WCAG 2.2 AA in both light and dark themes: at least 4.5:1 text contrast (3:1 for large text and UI components), full keyboard operation, visible focus states, and support for reduced motion.
