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
    r"\bORCID\b",
    r"\bPMID\b",
    r"\bPMCID\b",
    r"\bRCA\b",
    r"\bcodigo_ine_dep\b",
    r"\bprimary_institution_id\b",
    r"\bsources_count\b",
    r"\bfield_id\b",
    r"\baudit_status\b",
)

QUARANTINED_HOMONYM_IDS = {
    "I120753068",
    "I4210143738",
    "I4210146931",
    "I4210107451",
    "I4210108197",
    "I4210149083",
    "I4210133381",
    "I4210123397",
}

EXPECTED_PUBLIC_DATASETS = [
    ("bolivia-science-works", "Publicaciones"),
    ("bolivia-annual", "Serie"),
    ("bolivia-institutions", "Instituciones"),
    ("bolivia-collaborations", "Países"),
    ("bolivia-topics", "Disciplinas"),
    ("bolivia-dept-disciplines", "Territorio"),
    ("bolivia-inst-disciplines", "Especialidades"),
    ("bolivia-source-coverage", "Fuentes"),
]


def test_sync_pages_assets_read_only_domain_output(tmp_path: Path) -> None:
    out_public = tmp_path / "public"
    result = sync_pages_assets(repo_root=REPO_ROOT, public_dir=out_public)
    assert result["datasets_count"] == 8
    assert result["works_count"] == 505

    assert (out_public / ".nojekyll").is_file()
    assert (out_public / "data" / "dashboard_summary.json").is_file()
    assert (out_public / "data" / "bolivia_works.json").is_file()
    assert (out_public / "data" / "datasets_catalog.json").is_file()

    # Must NOT leak technical ODKN/OKF files or forensic audit dataset into public explorer assets
    assert not (out_public / ".well-known").exists()
    assert not (out_public / "viz.html").exists()
    assert not (out_public / "llms.txt").exists()
    assert not (out_public / "data" / "downloads" / "bolivia_institution_audit.csv").exists()

    catalog = json.loads((out_public / "data" / "datasets_catalog.json").read_text(encoding="utf-8"))
    slug_titles = [(d["slug"], d["title"]) for d in catalog["datasets"]]
    assert slug_titles == EXPECTED_PUBLIC_DATASETS
    assert all(
        "audit" not in d["slug"] and "bolivia_institution_audit" not in d["download_csv"]
        for d in catalog["datasets"]
    )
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
    assert hdata["datasets_count"] == 8

    summary = client.get("/api/summary")
    assert summary.status_code == 200
    sdata = summary.json()
    assert len(sdata["departments"]) == 9
    assert all(int(d["institutions_count"]) >= 1 for d in sdata["departments"])
    assert sdata["kpis"]["corpus_works_count"] == 505
    assert sdata["kpis"]["active_institutions"] == 47
    inst_ids = {i["institution_id"] for i in sdata["institutions"]}
    assert len(inst_ids) == 47
    assert inst_ids.isdisjoint(QUARANTINED_HOMONYM_IDS), (
        f"Quarantined homonyms leaked into /api/summary: {inst_ids & QUARANTINED_HOMONYM_IDS}"
    )

    datasets = client.get("/api/datasets")
    assert datasets.status_code == 200
    ddata = datasets.json()
    assert ddata["count"] == 8
    assert [(d["slug"], d["title"]) for d in ddata["datasets"]] == EXPECTED_PUBLIC_DATASETS
    assert all(d["slug"] != "bolivia-institution-audit" for d in ddata["datasets"])

    # New cross-dimensional API endpoints
    dept_disc = client.get("/api/dept-disciplines", params={"department": "Tarija"})
    assert dept_disc.status_code == 200
    assert dept_disc.json()["count"] >= 1
    assert all(r["department"] == "Tarija" for r in dept_disc.json()["items"])

    inst_disc = client.get("/api/inst-disciplines", params={"institution_id": "I122147150"})
    assert inst_disc.status_code == 200
    assert inst_disc.json()["count"] >= 1
    assert all(r["institution_id"] == "I122147150" for r in inst_disc.json()["items"])

    inst_collabs = client.get("/api/inst-collaborations", params={"country_code": "US"})
    assert inst_collabs.status_code == 200
    assert inst_collabs.json()["count"] >= 1
    assert all(r["country_code"] == "US" for r in inst_collabs.json()["items"])

    src_cov = client.get("/api/source-coverage")
    assert src_cov.status_code == 200
    assert src_cov.json()["count"] == 7

    # /api/search with year, department, institution_id, and source filters
    search = client.get("/api/search", params={"year_from": 2020, "year_to": 2026, "limit": 20})
    assert search.status_code == 200
    assert search.json()["count"] >= 1
    for w in search.json()["works"]:
        assert 2020 <= int(w["year"]) <= 2026

    lp_scielo = client.get(
        "/api/search",
        params={"department": "La Paz", "source": "scielo", "limit": 100},
    )
    assert lp_scielo.status_code == 200
    assert lp_scielo.json()["count"] >= 1
    for w in lp_scielo.json()["works"]:
        assert w["department"] == "La Paz"
        assert "scielo" in str(w.get("corroborated_sources") or w.get("source") or "").lower()

    umsa_multi = client.get(
        "/api/search",
        params={"institution_id": "I122147150", "source": "multi", "limit": 100},
    )
    assert umsa_multi.status_code == 200
    assert umsa_multi.json()["count"] >= 1
    for w in umsa_multi.json()["works"]:
        assert w["primary_institution_id"] == "I122147150"
        assert int(w["sources_count"]) >= 2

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
