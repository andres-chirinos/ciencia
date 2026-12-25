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

EXPECTED_DATOS_TABS = [
    "Publicaciones",
    "Serie",
    "Instituciones",
    "Países",
    "Disciplinas",
    "Territorio",
    "Especialidades",
    "Fuentes",
]

QUARANTINED_HOMONYM_LABELS = (
    "UNANDES",
    "La Salle",
    "UASB",
    "Loyola",
    "UNICEN",
    "Plan International",
)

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
    r"\bORCID\b",
    r"\bPMID\b",
    r"\bPMCID\b",
    r"\bRCA\b",
    r"\bworks_count\b",
    r"\boa_status\b",
    r"\bprimary_topic\b",
    r"\binstitution_type\b",
    r"\bcodigo_ine_dep\b",
    r"\bprimary_institution_id\b",
    r"\bsources_count\b",
    r"\bfield_id\b",
    r"\baudit_status\b",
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

                for heading in [el.inner_text().strip() for el in page.locator("main h3").all()]:
                    if heading:
                        _assert_single_word(heading, f"h3 on {route}")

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

            # Verify 9-department Bolivia choropleth on Resumen (including non-inverted winding order)
            page.goto(f"http://127.0.0.1:{port}/", wait_until="networkidle")
            page.wait_for_timeout(400)
            assert page.locator("#home-dept-bar").is_visible() is False, (
                "#home-dept-bar must remain hidden when no department is selected"
            )
            assert page.locator("#bolivia-map-home path.map-dept").count() == 9, (
                "Bolivia map must render all 9 departments"
            )
            dept_boxes = page.evaluate(
                """() => Array.from(document.querySelectorAll('#bolivia-map-home path.map-dept')).map((el) => {
                  const b = el.getBBox();
                  return {
                    dept: el.getAttribute('data-dept'),
                    x: b.x,
                    y: b.y,
                    w: b.width,
                    h: b.height,
                  };
                })"""
            )
            by_dept = {item["dept"]: item for item in dept_boxes}
            for item in dept_boxes:
                assert 25 < item["w"] < 260, f"Suspicious SVG width for {item}"
                assert 25 < item["h"] < 260, f"Suspicious SVG height for {item}"
            assert by_dept["Pando"]["y"] < by_dept["Tarija"]["y"] - 180, (
                f"Pando must be far north of Tarija, got {by_dept['Pando']} vs {by_dept['Tarija']}"
            )
            assert by_dept["Santa Cruz"]["x"] > by_dept["La Paz"]["x"] + 60, (
                f"Santa Cruz must be east of La Paz, got {by_dept['Santa Cruz']} vs {by_dept['La Paz']}"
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

            # Verify /instituciones/: 9/9 depts, zero homonyms, Tarija (UAJMS) & Pando (UAP) present,
            # sortable table, and interactive #inst-profile-dialog
            page.goto(f"http://127.0.0.1:{port}/instituciones/", wait_until="networkidle")
            page.wait_for_timeout(500)
            assert page.locator("#bolivia-map-inst path.map-dept").count() == 9
            tbody_text = page.locator("#inst-tbody").inner_text()
            for homonym in QUARANTINED_HOMONYM_LABELS:
                assert homonym not in tbody_text, f"Quarantined homonym {homonym!r} leaked in #inst-tbody"
            assert "UAJMS" in tbody_text and "Tarija" in tbody_text, "Tarija (UAJMS) missing from #inst-tbody"
            assert "UAP" in tbody_text and "Pando" in tbody_text, "Pando (UAP) missing from #inst-tbody"

            # Open institutional profile <dialog> by clicking the first institution button
            page.locator("#inst-tbody button[data-open-inst]").first.click()
            page.wait_for_timeout(300)
            assert page.locator("#inst-profile-dialog").evaluate("el => el.open") is True
            dialog_text = page.locator("#inst-profile-dialog").inner_text()
            assert "disciplinas principales" in dialog_text.lower()
            assert "países socios" in dialog_text.lower()
            assert page.locator("#inst-profile-dialog .inst-mini-row").count() >= 2
            for pattern in FORBIDDEN_JARGON:
                assert not re.search(pattern, dialog_text, re.IGNORECASE), (
                    f"Jargon {pattern!r} leaked into #inst-profile-dialog"
                )
            buscador_link = page.locator('#inst-profile-dialog a[href*="/buscador/?inst="]')
            assert buscador_link.count() >= 1, "Dialog must link to /buscador/?inst=..."
            page.locator("#inst-dialog-close").click()
            page.wait_for_timeout(150)
            assert page.locator("#inst-profile-dialog").evaluate("el => el.open") is False

            sort_btn = page.locator('#inst-table thead th button:has-text("Citaciones")')
            sort_btn.click()
            page.wait_for_timeout(200)
            sorted_th = page.locator("#inst-table thead th[aria-sort]")
            assert sorted_th.count() == 1

            # Verify /buscador/ URL deep-link filters (?dept=La%20Paz&source=scielo) and year range
            page.goto(
                f"http://127.0.0.1:{port}/buscador/?dept=La%20Paz&source=scielo",
                wait_until="networkidle",
            )
            page.wait_for_timeout(500)
            assert page.locator("#f-dept").input_value() == "La Paz"
            assert page.locator("#f-source").input_value() == "scielo"
            assert page.locator("#search-works-list li").count() >= 1
            filtered_status = page.locator("#search-status").inner_text()
            assert "de 505" in filtered_status or "505" in filtered_status
            assert "SciELO Bolivia" in page.locator("#search-active-chips").inner_text()
            assert "La Paz" in page.locator("#search-active-chips").inner_text()

            page.goto(f"http://127.0.0.1:{port}/buscador/", wait_until="networkidle")
            page.wait_for_timeout(400)
            assert page.locator("#f-year-from option").count() >= 5
            page.locator("#f-year-from").select_option("2020")
            page.locator("#f-year-to").select_option("2026")
            page.wait_for_timeout(200)
            assert "2020–2026" in page.locator("#search-status").inner_text()

            # Verify /datos/ renders all 8 single-word thematic tabs, opens on Publicaciones, and paginates
            page.goto(f"http://127.0.0.1:{port}/datos/", wait_until="networkidle")
            page.wait_for_timeout(400)
            tab_labels = [
                el.inner_text().strip() for el in page.locator('#dataset-tabs [role="tab"]').all()
            ]
            assert tab_labels == EXPECTED_DATOS_TABS, f"Unexpected /datos/ tabs: {tab_labels}"
            for lbl in tab_labels:
                _assert_single_word(lbl, "tab on /datos/")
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
