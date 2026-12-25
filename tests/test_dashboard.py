"""Tests for the minimalist editorial Astro + Observable JS explorer and FastAPI backend."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parent.parent
DASHBOARD_DIR = REPO_ROOT / "dashboard"
SCRIPTS_DIR = REPO_ROOT / "scripts"
for p in (DASHBOARD_DIR, SCRIPTS_DIR, REPO_ROOT / "src"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from server import create_app
from sync_pages_assets import sync_pages_assets

FORBIDDEN_UI_TERMS = (
    r"\bODKN\b",
    r"\bOKF\b",
    r"\bODCS\b",
    r"\bXKOS\b",
    r"\bDuckDB\b",
    r"\bMCP\b",
    r"\bOpenAPI\b",
    r"\bTLP:CLEAR\b",
    r"\bCrosswalk",
    r"\bSHA-256\b",
    r"\bROR\b",
)


def test_sync_pages_assets_read_only_domain_output(tmp_path: Path) -> None:
    out_public = tmp_path / "public"
    result = sync_pages_assets(repo_root=REPO_ROOT, public_dir=out_public)
    assert result["datasets_count"] == 5
    assert result["works_count"] == 168

    assert (out_public / ".nojekyll").is_file()
    assert (out_public / "data" / "dashboard_summary.json").is_file()
    assert (out_public / "data" / "bolivia_works.json").is_file()
    assert (out_public / "data" / "datasets_catalog.json").is_file()

    # Must NOT leak technical ODKN/OKF files into public explorer assets
    assert not (out_public / ".well-known").exists()
    assert not (out_public / "viz.html").exists()
    assert not (out_public / "llms.txt").exists()

    catalog = json.loads((out_public / "data" / "datasets_catalog.json").read_text(encoding="utf-8"))
    slugs = [d["slug"] for d in catalog["datasets"]]
    assert slugs == [
        "bolivia-science-works",
        "bolivia-annual",
        "bolivia-institutions",
        "bolivia-collaborations",
        "bolivia-topics",
    ]
    for ds in catalog["datasets"]:
        assert len(ds["title"].split()) == 1, f"Dataset tab title must be single word: {ds['title']}"
        assert (out_public / ds["download_csv"]).is_file()


def test_fastapi_editorial_routes_and_domain_apis() -> None:
    app = create_app(repo_root=REPO_ROOT)
    client = TestClient(app)

    health = client.get("/api/health")
    assert health.status_code == 200
    hdata = health.json()
    assert hdata["status"] == "ok"
    assert hdata["astro_built"] is True
    assert hdata["knowledge_available"] is True
    assert hdata["datasets_count"] == 5

    summary = client.get("/api/summary")
    assert summary.status_code == 200
    sdata = summary.json()
    assert len(sdata["departments"]) == 9
    assert sdata["kpis"]["corpus_works_count"] == 168
    assert sdata["kpis"]["active_institutions"] == 24
    inst_ids = {i["institution_id"] for i in sdata["institutions"]}
    assert "I4210143738" not in inst_ids, "UNANDES homonym must be quarantined"

    datasets = client.get("/api/datasets")
    assert datasets.status_code == 200
    assert datasets.json()["count"] == 5

    search = client.get("/api/search", params={"year_from": 2020, "year_to": 2026, "limit": 20})
    assert search.status_code == 200
    assert search.json()["count"] >= 1
    for w in search.json()["works"]:
        assert 2020 <= int(w["year"]) <= 2026

    # Technical /catalogo and legacy /api/okf/catalog are retired
    assert client.get("/catalogo").status_code == 404
    assert client.get("/api/okf/catalog").status_code == 404

    # Machine-readable /knowledge/ static mount resolves cleanly
    k_idx = client.get("/knowledge/index.md")
    assert k_idx.status_code == 200
    assert "okf_version" in k_idx.text

    # All 5 editorial pages return HTTP 200
    for route in ("/", "/instituciones/", "/colaboracion/", "/buscador/", "/datos/"):
        resp = client.get(route)
        assert resp.status_code == 200, f"Route {route} failed"
        assert "<!doctype html>" in resp.text.lower()


def test_editorial_source_guardrails_single_word_and_zero_jargon() -> None:
    pages_dir = DASHBOARD_DIR / "src" / "pages"
    assert not (pages_dir / "catalogo.astro").exists()

    for astro_file in sorted((DASHBOARD_DIR / "src").rglob("*.astro")):
        text = astro_file.read_text(encoding="utf-8")
        assert not re.search(r'\bclass="[^"]*\b(badge|tag|pill)\b', text, re.IGNORECASE), (
            f"Forbidden badge/tag/pill class in {astro_file.name}"
        )

    # Verify built dist HTML contains zero technical jargon and single-word titles
    dist_dir = DASHBOARD_DIR / "dist"
    assert (dist_dir / "index.html").is_file()
    assert (dist_dir / "knowledge" / "index.md").is_file()
    assert not (dist_dir / "catalogo").exists()

    for rel in (
        "index.html",
        "instituciones/index.html",
        "colaboracion/index.html",
        "buscador/index.html",
        "datos/index.html",
    ):
        html = (dist_dir / rel).read_text(encoding="utf-8")
        # Strip script/style blocks for visible copy scan
        visible = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.DOTALL | re.IGNORECASE)
        visible_text = re.sub(r"<[^>]+>", " ", visible)
        for pattern in FORBIDDEN_UI_TERMS:
            assert not re.search(pattern, visible_text, re.IGNORECASE), (
                f"Jargon {pattern!r} leaked in built {rel}"
            )


def test_ci_and_pages_workflows_publish_knowledge_and_validate() -> None:
    ci_text = (REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert "odkn validate knowledge --strict --check-crosswalk --json" in ci_text
    assert "odkn schema-index --check knowledge" in ci_text
    assert "cp -R knowledge dashboard/dist/knowledge" in ci_text

    pages_text = (REPO_ROOT / ".github" / "workflows" / "deploy-pages.yml").read_text(
        encoding="utf-8"
    )
    assert "steps.pages.outputs.origin" in pages_text
    assert "cp -R knowledge dashboard/dist/knowledge" in pages_text
    assert "actions/configure-pages@v5" in pages_text
    assert "actions/upload-pages-artifact@v3" in pages_text
    assert "actions/deploy-pages@v4" in pages_text
