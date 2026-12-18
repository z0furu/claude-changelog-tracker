from __future__ import annotations

import functools
import http.server
import json
import os
import socketserver
import threading
from pathlib import Path
from typing import Iterator

import pytest
from playwright.sync_api import Browser, Page, sync_playwright


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:  # noqa: A002
        pass


class _ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


@pytest.fixture(scope="session")
def site_dir() -> Path:
    """Target directory under test. CI sets SITE_DIR=_site to test the actual deploy bundle."""
    env_dir = os.environ.get("SITE_DIR")
    if env_dir:
        path = Path(env_dir).resolve()
    else:
        path = Path(__file__).resolve().parent.parent
    assert path.is_dir(), f"SITE_DIR does not exist: {path}"
    return path


@pytest.fixture(scope="session")
def site_data(site_dir: Path) -> dict:
    data_path = site_dir / "data.json"
    assert data_path.is_file(), f"Missing data.json in {site_dir}"
    return json.loads(data_path.read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def base_url(site_dir: Path) -> Iterator[str]:
    handler = functools.partial(_QuietHandler, directory=str(site_dir))
    server = _ReusableTCPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        server.shutdown()
        server.server_close()


@pytest.fixture(scope="session")
def browser() -> Iterator[Browser]:
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        try:
            yield b
        finally:
            b.close()


def _attach_error_listeners(page: Page, base_url: str) -> dict[str, list[str]]:
    errors: dict[str, list[str]] = {
        "pageerrors": [],
        "console_errors": [],
        "failed_local_requests": [],
    }

    page.on("pageerror", lambda exc: errors["pageerrors"].append(str(exc)))

    def on_console(msg) -> None:
        if msg.type != "error":
            return
        text = msg.text
        # Ignore benign third-party network errors (e.g. Firebase/CDN blocked in offline CI)
        if any(
            host in text
            for host in (
                "gstatic.com",
                "googleapis.com",
                "firebase",
                "fonts.google",
                "Failed to load resource: net::ERR_",
            )
        ):
            return
        errors["console_errors"].append(text)

    def on_response(resp) -> None:
        if resp.url.startswith(base_url) and resp.status >= 400:
            errors["failed_local_requests"].append(f"{resp.status} {resp.url}")

    page.on("console", on_console)
    page.on("response", on_response)
    return errors


def _assert_no_runtime_errors(errors: dict[str, list[str]]) -> None:
    assert not errors["pageerrors"], f"Uncaught page errors: {errors['pageerrors']}"
    assert not errors["console_errors"], f"Console errors: {errors['console_errors']}"
    assert not errors["failed_local_requests"], (
        f"Failed local asset requests: {errors['failed_local_requests']}"
    )


@pytest.fixture()
def desktop_page(browser: Browser, base_url: str) -> Iterator[Page]:
    context = browser.new_context(viewport={"width": 1440, "height": 900})
    page = context.new_page()
    errors = _attach_error_listeners(page, base_url)
    try:
        yield page
        _assert_no_runtime_errors(errors)
    finally:
        context.close()


@pytest.fixture()
def mobile_page(browser: Browser, base_url: str) -> Iterator[Page]:
    context = browser.new_context(
        viewport={"width": 375, "height": 812},
        is_mobile=True,
        has_touch=True,
    )
    page = context.new_page()
    errors = _attach_error_listeners(page, base_url)
    try:
        yield page
        _assert_no_runtime_errors(errors)
    finally:
        context.close()
