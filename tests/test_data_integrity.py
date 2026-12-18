from __future__ import annotations

import json
import re
from pathlib import Path


DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def test_required_root_files_exist(site_dir: Path) -> None:
    for rel in ("index.html", "data.json", "site.webmanifest"):
        path = site_dir / rel
        assert path.is_file(), f"Required deploy file missing: {rel}"
        assert path.stat().st_size > 0, f"Required deploy file is empty: {rel}"


def test_data_json_schema_and_asset_links(site_dir: Path, site_data: dict) -> None:
    assert "items" in site_data and isinstance(site_data["items"], list)
    items = site_data["items"]
    assert len(items) > 0, "data.json items should not be empty"
    assert site_data.get("last_synced_at"), "data.json missing last_synced_at"

    seen_ids: set[str] = set()
    missing_assets: list[str] = []

    for idx, item in enumerate(items):
        item_id = item.get("id")
        assert item_id and isinstance(item_id, str), f"Item #{idx} missing valid id"
        assert item_id not in seen_ids, f"Duplicate item id: {item_id}"
        seen_ids.add(item_id)

        date_val = item.get("date", "")
        assert DATE_RE.match(str(date_val)), f"Item {item_id} has invalid date: {date_val!r}"
        assert item.get("title"), f"Item {item_id} missing title"
        assert item.get("summary"), f"Item {item_id} missing summary"
        assert item.get("url"), f"Item {item_id} missing url"

        for field in ("diagram", "translation_path"):
            ref = item.get(field)
            if not ref:
                continue
            rel = ref.removeprefix("./")
            target = site_dir / rel
            if not target.is_file() or target.stat().st_size == 0:
                missing_assets.append(f"{item_id}.{field} -> {ref}")

    assert not missing_assets, f"Missing or empty referenced assets: {missing_assets[:10]}"


def test_webmanifest_and_icons_exist(site_dir: Path) -> None:
    manifest_path = site_dir / "site.webmanifest"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest.get("name"), "site.webmanifest missing name"
    icons = manifest.get("icons", [])
    assert len(icons) > 0, "site.webmanifest should define icons"

    for icon in icons:
        src = icon.get("src", "")
        assert src, f"Icon entry missing src: {icon}"
        rel = src.split("?", 1)[0].split("#", 1)[0].removeprefix("./").removeprefix("/")
        icon_file = site_dir / rel
        assert icon_file.is_file() and icon_file.stat().st_size > 0, (
            f"Manifest icon missing or empty: {src}"
        )


def test_index_html_local_head_assets_exist(site_dir: Path) -> None:
    html = (site_dir / "index.html").read_text(encoding="utf-8")
    head_match = re.search(r"<head[^>]*>(.*?)</head>", html, re.DOTALL | re.IGNORECASE)
    assert head_match, "index.html missing <head>"
    head = head_match.group(1)

    all_refs = re.findall(r'(?:href|src)="([^"]+)"', head)
    local_refs = [
        ref
        for ref in all_refs
        if not ref.startswith(("http://", "https://", "//", "data:", "mailto:", "#"))
    ]
    assert local_refs, "Expected local asset references in <head>"
    missing = [
        ref
        for ref in local_refs
        if not (site_dir / ref.split("?", 1)[0].split("#", 1)[0].removeprefix("./").removeprefix("/")).is_file()
    ]
    assert not missing, f"Missing local assets referenced in <head>: {missing}"
