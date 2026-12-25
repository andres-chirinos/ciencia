"""End-to-end Playwright verification for the editorial Ciencia Bolivia web explorer."""

from __future__ import annotations

import http.server
import re
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

DIST_DIR = Path(__file__).resolve().parents[1] / "dist"

ROUTES = ("/", "/instituciones/", "/colaboracion/", "/buscador/", "/datos/")

EXPECTED_NAV = ["Resumen", "Instituciones", "Colaboración", "Buscador", "Datos"]

FORBIDDEN_JARGON = (
    r"\bODKN\b",
    r"\bOKF\b",
    r"\bODCS\b",
    r"\bXKOS\b",
    r"\bPlane 0\b",
    r"\bDuckDB\b",
    r"\bSQL\b",
    r"\bMCP\b",
    r"\bOpenAPI\b",
    r"\bine-dpa\b",
    r"\bTier 1\b",
    r"\bTier 2\b",
    r"\bTLP:CLEAR\b",
    r"\bCrosswalk",
    r"\b1:0\b",
    r"\bcuarentena\b",
    r"\bSHA-256\b",
    r"\bRFC-4180\b",
    r"\bROR\b",
    r"\bSnapshot\b",
    r"\bAPI\b",
    r"\bworks_count\b",
    r"\boa_status\b",
    r"\bprimary_topic\b",
    r"\binstitution_type\b",
)


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DIST_DIR), **kwargs)

    def log_message(self, format: str, *args) -> None:
        return


def _assert_single_word(label: str, context: str) -> None:
    words = label.strip().split()
    assert len(words) == 1, f"Expected single-word title for {context}, got {label!r}"


def run_suite() -> None:
    assert (DIST_DIR / "index.html").is_file(), f"Missing built site at {DIST_DIR}"
    assert not (DIST_DIR / "catalogo").exists(), "Technical /catalogo/ route must not exist"
    assert (DIST_DIR / "knowledge" / "index.md").is_file(), (
        "Published ODKN bundle missing at dist/knowledge/index.md"
    )

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _QuietHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            context = browser.new_context(viewport={"width": 1440, "height": 900})
            page = context.new_page()

            external_requests: list[str] = []
            page.on(
                "request",
                lambda req: (
                    external_requests.append(req.url)
                    if not req.url.startswith((f"http://127.0.0.1:{port}", "data:", "blob:"))
                    else None
                ),
            )

            for route in ROUTES:
                errors: list[str] = []

                def on_console(msg, bucket=errors):
                    if msg.type == "error":
                        bucket.append(f"console: {msg.text}")

                def on_pageerror(exc, bucket=errors):
                    bucket.append(f"pageerror: {exc}")

                page.on("console", on_console)
                page.on("pageerror", on_pageerror)

                resp = page.goto(f"http://127.0.0.1:{port}{route}", wait_until="networkidle")
                assert resp is not None and resp.status == 200, f"{route} returned {resp}"
                page.wait_for_timeout(600)

                nav_labels = [
                    el.inner_text().strip() for el in page.locator(".obs-nav-desktop a").all()
                ]
                assert nav_labels == EXPECTED_NAV, f"Unexpected nav on {route}: {nav_labels}"
                for lbl in nav_labels:
                    _assert_single_word(lbl, f"nav on {route}")

                h1s = [el.inner_text().strip() for el in page.locator("main h1").all()]
                assert len(h1s) == 1, f"Expected one h1 on {route}, got {h1s}"
                _assert_single_word(h1s[0], f"h1 on {route}")

                h2s = [el.inner_text().strip() for el in page.locator("main h2").all()]
                assert len(h2s) >= 2, f"Expected >=2 h2 cards on {route}, got {h2s}"
                for heading in h2s:
                    _assert_single_word(heading, f"h2 on {route}")

                for tab in page.locator("main [role='tab']").all():
                    _assert_single_word(tab.inner_text().strip(), f"tab on {route}")

                assert page.locator("main svg").count() >= 1, f"Expected rendered SVG on {route}"
                overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
                assert not overflow, f"Horizontal overflow on desktop {route}"

                body_text = page.locator("body").inner_text()
                for pattern in FORBIDDEN_JARGON:
                    assert not re.search(pattern, body_text, re.IGNORECASE), (
                        f"Jargon {pattern!r} leaked into visible text on {route}"
                    )

                assert not errors, f"Runtime errors on {route}: {errors}"
                page.remove_listener("console", on_console)
                page.remove_listener("pageerror", on_pageerror)

            # Verify 9-department Bolivia choropleth on Resumen & Instituciones
            page.goto(f"http://127.0.0.1:{port}/", wait_until="networkidle")
            page.wait_for_timeout(400)
            assert page.locator("#bolivia-map-home path.map-dept").count() == 9, (
                "Bolivia map must render all 9 departments"
            )

            # Verify native <dialog> global search
            page.locator('[data-testid="global-search-open"]').click()
            page.wait_for_timeout(250)
            assert page.locator("#global-search-dialog").evaluate("el => el.open") is True
            page.locator('[data-testid="global-search-input"]').fill("San Andrés")
            page.wait_for_timeout(250)
            assert page.locator('[data-testid="global-search-results"] li').count() >= 1
            # First Escape clears native <input type="search">, second closes <dialog>
            page.keyboard.press("Escape")
            page.keyboard.press("Escape")
            page.wait_for_timeout(150)
            assert page.locator("#global-search-dialog").evaluate("el => el.open") is False

            # Verify accessible sortable table and UNANDES exclusion on /instituciones/
            page.goto(f"http://127.0.0.1:{port}/instituciones/", wait_until="networkidle")
            page.wait_for_timeout(400)
            assert page.locator("#bolivia-map-inst path.map-dept").count() == 9
            assert "UNANDES" not in page.locator("#inst-tbody").inner_text()
            sort_btn = page.locator('#inst-table thead th button:has-text("Citaciones")')
            sort_btn.click()
            page.wait_for_timeout(200)
            sorted_th = page.locator("#inst-table thead th[aria-sort]")
            assert sorted_th.count() == 1

            # Verify time range selector on /buscador/
            page.goto(f"http://127.0.0.1:{port}/buscador/", wait_until="networkidle")
            page.wait_for_timeout(400)
            assert page.locator("#f-year-from option").count() >= 5
            page.locator("#f-year-from").select_option("2020")
            page.locator("#f-year-to").select_option("2026")
            page.wait_for_timeout(200)
            assert "2020–2026" in page.locator("#search-status").inner_text()

            # Verify /datos/ opens on Publicaciones (articles DB) and paginates
            page.goto(f"http://127.0.0.1:{port}/datos/", wait_until="networkidle")
            page.wait_for_timeout(400)
            active_tab = page.locator('#dataset-tabs [role="tab"][aria-selected="true"]').inner_text().strip()
            assert active_tab == "Publicaciones"
            assert "Página 1 de" in page.locator("#datos-page-info").inner_text()
            page.locator("#datos-next").click()
            page.wait_for_timeout(150)
            assert "Página 2 de" in page.locator("#datos-page-info").inner_text()

            # Verify mobile 390x844 has zero horizontal overflow on all routes
            mobile = browser.new_context(viewport={"width": 390, "height": 844})
            mpage = mobile.new_page()
            for route in ROUTES:
                resp = mpage.goto(f"http://127.0.0.1:{port}{route}", wait_until="networkidle")
                assert resp is not None and resp.status == 200
                mpage.wait_for_timeout(400)
                m_overflow = mpage.evaluate(
                    "document.documentElement.scrollWidth > window.innerWidth"
                )
                assert not m_overflow, f"Horizontal overflow on mobile 390x844 {route}"
            mobile.close()

            assert not external_requests, f"Offline-first violated: {external_requests}"
            browser.close()
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    run_suite()
    print("PLAYWRIGHT EDITORIAL VERIFICATION PASSED (desktop + mobile + offline + 0 jargon)")
    sys.exit(0)
