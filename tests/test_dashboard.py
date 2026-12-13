"""FastAPI TestClient tests for Ciencia Bolivia (Astro 5 + Observable JS + FastAPI API)."""

from __future__ import annotations

import base64
import csv
import json
import re
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from dashboard.server import create_app

ASTRO_PAGE_PATHS = ("/", "/instituciones", "/colaboracion", "/buscador", "/catalogo")


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _strip_tags(fragment: str) -> str:
    return re.sub(r"<[^>]+>", " ", fragment).strip()


@pytest.fixture()
def dashboard_client(tmp_path: Path) -> TestClient:
    """Create a FastAPI TestClient backed by a deterministic temporary bundle & data dir."""
    data_dir = tmp_path / "data"
    data_dir.mkdir()

    _write_csv(
        data_dir / "bolivia_works.csv",
        [
            "work_id",
            "title",
            "abstract",
            "authors",
            "institutions",
            "primary_institution",
            "countries",
            "year",
            "publication_date",
            "venue",
            "primary_topic",
            "topics",
            "is_open_access",
            "oa_url",
            "doi",
            "source",
            "sources",
            "cited_by_count",
        ],
        [
            {
                "work_id": "W1",
                "title": "Extracción sostenible de litio en el Salar de Uyuni",
                "abstract": "Evaluación hidrogeoquímica en Potosí, Bolivia.",
                "authors": "M. Quispe; A. Mamani",
                "institutions": "Universidad Mayor de San Andrés",
                "primary_institution": "Universidad Mayor de San Andrés",
                "countries": "BO;FR",
                "year": 2024,
                "publication_date": "2024-05-10",
                "venue": "Journal of Cleaner Production",
                "primary_topic": "Ciencias de la Tierra y Ambiente/Litio",
                "topics": "Ciencias de la Tierra y Ambiente/Litio;Química",
                "is_open_access": True,
                "oa_url": "https://example.org/litio.pdf",
                "doi": "10.1016/j.bo.2024.001",
                "source": "openalex",
                "sources": "openalex;crossref",
                "cited_by_count": 28,
            },
            {
                "work_id": "W2",
                "title": "Vigilancia epidemiológica de Chagas en Cochabamba",
                "abstract": "Estudio clínico en valles interandinos de Bolivia.",
                "authors": "C. Rojas",
                "institutions": "Universidad Mayor de San Simón",
                "primary_institution": "Universidad Mayor de San Simón",
                "countries": "BO;ES",
                "year": 2022,
                "publication_date": "2022-08-14",
                "venue": "PLOS Neglected Tropical Diseases",
                "primary_topic": "Medicina y Salud Pública",
                "topics": "Medicina y Salud Pública",
                "is_open_access": False,
                "oa_url": "",
                "doi": "10.1371/journal.pone.2022.002",
                "source": "europepmc",
                "sources": "europepmc;openalex",
                "cited_by_count": 15,
            },
        ],
    )

    _write_csv(
        data_dir / "bolivia_institutions.csv",
        [
            "institution_id",
            "name",
            "short_name",
            "ror_id",
            "city",
            "department",
            "country_code",
            "institution_type",
            "works_count",
            "oa_works_count",
            "oa_rate",
            "cited_by_count",
            "avg_citations",
            "h_index_est",
            "top_discipline",
            "rank",
        ],
        [
            {
                "institution_id": "I1",
                "name": "Universidad Mayor de San Andrés",
                "short_name": "UMSA",
                "ror_id": "https://ror.org/012345678",
                "city": "La Paz",
                "department": "La Paz",
                "country_code": "BO",
                "institution_type": "education",
                "works_count": 4200,
                "oa_works_count": 2850,
                "oa_rate": 67.86,
                "cited_by_count": 58000,
                "avg_citations": 13.81,
                "h_index_est": 82,
                "top_discipline": "Medicina y Salud Pública",
                "rank": 1,
            },
            {
                "institution_id": "I2",
                "name": "Universidad Mayor de San Simón",
                "short_name": "UMSS",
                "ror_id": "https://ror.org/098765432",
                "city": "Cochabamba",
                "department": "Cochabamba",
                "country_code": "BO",
                "institution_type": "education",
                "works_count": 2950,
                "oa_works_count": 2100,
                "oa_rate": 71.19,
                "cited_by_count": 37400,
                "avg_citations": 12.68,
                "h_index_est": 69,
                "top_discipline": "Ciencias Agrícolas y Biológicas",
                "rank": 2,
            },
        ],
    )

    _write_csv(
        data_dir / "bolivia_collaborations.csv",
        [
            "country_code",
            "country_name",
            "region",
            "shared_works_count",
            "oa_shared_works_count",
            "oa_rate",
            "cited_by_count",
            "avg_citations",
            "share_of_intl_pct",
            "top_shared_discipline",
        ],
        [
            {
                "country_code": "US",
                "country_name": "Estados Unidos",
                "region": "América del Norte",
                "shared_works_count": 3840,
                "oa_shared_works_count": 2553,
                "oa_rate": 66.48,
                "cited_by_count": 94464,
                "avg_citations": 24.6,
                "share_of_intl_pct": 18.5,
                "top_shared_discipline": "Medicina y Salud Pública",
            },
            {
                "country_code": "BR",
                "country_name": "Brasil",
                "region": "América Latina y Caribe",
                "shared_works_count": 3120,
                "oa_shared_works_count": 2250,
                "oa_rate": 72.12,
                "cited_by_count": 51168,
                "avg_citations": 16.4,
                "share_of_intl_pct": 15.0,
                "top_shared_discipline": "Ciencias Agrícolas y Biológicas",
            },
        ],
    )

    _write_csv(
        data_dir / "bolivia_topics.csv",
        [
            "topic_id",
            "topic_name",
            "field_name",
            "works_count",
            "oa_works_count",
            "oa_rate",
            "cited_by_count",
            "avg_citations",
            "share_pct",
            "growth_2015_2025_pct",
        ],
        [
            {
                "topic_id": "T1001",
                "topic_name": "Medicina y Salud Pública",
                "field_name": "Health Sciences",
                "works_count": 4100,
                "oa_works_count": 2860,
                "oa_rate": 69.76,
                "cited_by_count": 67240,
                "avg_citations": 16.4,
                "share_pct": 35.0,
                "growth_2015_2025_pct": 112.5,
            }
        ],
    )

    _write_csv(
        data_dir / "bolivia_annual.csv",
        ["year", "works_count", "oa_works_count", "oa_rate", "cited_by_count", "intl_collab_works"],
        [
            {"year": 2020, "works_count": 1200, "oa_works_count": 820, "oa_rate": 68.33, "cited_by_count": 15200, "intl_collab_works": 760},
            {"year": 2024, "works_count": 1580, "oa_works_count": 1140, "oa_rate": 72.15, "cited_by_count": 9800, "intl_collab_works": 1020},
        ],
    )

    summary_snapshot = {
        "kpis": {
            "total_works": 2780,
            "total_oa_works": 1960,
            "oa_rate": 70.5,
            "total_citations": 25000,
            "avg_citations": 8.99,
            "active_institutions": 2,
            "partner_countries": 2,
        },
        "annual_trends": [
            {"year": 2020, "works_count": 1200, "oa_works_count": 820, "oa_rate": 68.33, "cited_by_count": 15200},
            {"year": 2024, "works_count": 1580, "oa_works_count": 1140, "oa_rate": 72.15, "cited_by_count": 9800},
        ],
        "institutions": [],
        "collaborations": [],
        "topics": [],
        "recent_works": [],
        "sources_coverage": [{"source": "openalex", "indexed_works": 2, "primary_works": 1, "share_pct": 100.0}],
        "provenance": {"data_mode": "baseline_curated", "generated_at": "2026-11-29T16:00:00Z"},
    }
    (data_dir / "dashboard_summary.json").write_text(json.dumps(summary_snapshot), encoding="utf-8")

    (tmp_path / "index.md").write_text(
        "---\n"
        'okf_version: "0.3"\n'
        'title: "Ciencia Abierta Bolivia"\n'
        'description: "Test ODKN bundle"\n'
        'license: "CC-BY-4.0"\n'
        "x-odkn:\n"
        "  base_uri: https://andres-chirinos.github.io/ciencia/\n"
        "  tlp_ceiling: TLP:CLEAR\n"
        "  prefixes:\n"
        "    wd: https://www.wikidata.org/wiki/\n"
        "---\n# Ciencia Abierta Bolivia\n",
        encoding="utf-8",
    )
    (tmp_path / "llms.txt").write_text("# Catalog\n- OpenAlex\n", encoding="utf-8")
    (tmp_path / "viz.html").write_text("<html><body>ODKN Graph</body></html>", encoding="utf-8")
    (tmp_path / "mcp_config.example.json").write_text('{"mcpServers": {}}', encoding="utf-8")

    conn_dir = tmp_path / "connectors"
    conn_dir.mkdir()
    (conn_dir / "index.md").write_text("# Connectors\n", encoding="utf-8")
    (conn_dir / "openalex.md").write_text(
        "---\n"
        "type: API Endpoint\n"
        "title: Conector OpenAlex\n"
        "resource: https://api.openalex.org/works\n"
        "tags:\n"
        "  - secret-tag\n"
        '  - "TLP:CLEAR"\n'
        "x-odkn:\n"
        "  contracts:\n"
        "    - standard: openapi/3.1.0\n"
        "      path: /connectors/openalex/openapi.yaml\n"
        "  relations:\n"
        "    - predicate: skos:exactMatch\n"
        "      ref: wd:Q107507571\n"
        "---\n# OpenAlex\n",
        encoding="utf-8",
    )

    ds_dir = tmp_path / "datasets"
    ds_dir.mkdir()
    (ds_dir / "index.md").write_text("# Datasets\n", encoding="utf-8")
    (ds_dir / "bolivia-science-works.md").write_text(
        "---\n"
        "type: Dataset\n"
        "title: Bolivia Science Works\n"
        "resource: /data/bolivia_works.csv\n"
        "tags:\n"
        "  - bolivia\n"
        '  - "TLP:CLEAR"\n'
        "x-odkn:\n"
        "  metadata:\n"
        "    - standard: datapackage/2.0\n"
        "      path: /datasets/bolivia-science-works/datapackage.yaml\n"
        "      license: CC-BY-4.0\n"
        "  contracts:\n"
        "    - standard: tableschema/datapackage\n"
        "      path: /datasets/bolivia-science-works/datapackage.yaml\n"
        "  relations:\n"
        "    - predicate: skos:relatedMatch\n"
        "      ref: wd:Q591041\n"
        "---\n# Works\n",
        encoding="utf-8",
    )

    odkn_dir = tmp_path / ".odkn"
    (odkn_dir / "access" / "connectors").mkdir(parents=True)
    (odkn_dir / "policy" / "connectors").mkdir(parents=True)
    (odkn_dir / "access" / "datasets").mkdir(parents=True)
    (odkn_dir / "policy" / "datasets").mkdir(parents=True)
    (odkn_dir / "access" / "connectors" / "openalex.access.json").write_text(
        json.dumps({"schema_version": "0.4", "concept_id": "connectors/openalex", "resources": [{"id": "oa", "access_kind": "data-service"}]}),
        encoding="utf-8",
    )
    (odkn_dir / "policy" / "connectors" / "openalex.policy.json").write_text(
        json.dumps({"schema_version": "0.3", "concept_id": "connectors/openalex", "authoritative": False, "access_tier_hint": "L0"}),
        encoding="utf-8",
    )
    (odkn_dir / "access" / "datasets" / "bolivia-science-works.access.json").write_text(
        json.dumps({"schema_version": "0.4", "concept_id": "datasets/bolivia-science-works", "resources": [{"id": "works", "access_kind": "tabular-descriptor"}]}),
        encoding="utf-8",
    )
    (odkn_dir / "policy" / "datasets" / "bolivia-science-works.policy.json").write_text(
        json.dumps({"schema_version": "0.3", "concept_id": "datasets/bolivia-science-works", "authoritative": False, "access_tier_hint": "L0"}),
        encoding="utf-8",
    )
    (odkn_dir / "manifest.json").write_text(
        json.dumps({"schema_version": "0.3", "generated_at": "2026-12-13T04:00:00Z", "concepts": [{"concept_id": "connectors/openalex"}, {"concept_id": "datasets/bolivia-science-works"}]}),
        encoding="utf-8",
    )

    dash_link = tmp_path / "dashboard"
    dash_link.symlink_to(REPO_ROOT / "dashboard")

    app = create_app(data_dir=data_dir, repo_root=tmp_path)
    return TestClient(app)


def test_astro_pages_and_assets_served(dashboard_client: TestClient) -> None:
    asset_urls: set[str] = set()

    for route in ASTRO_PAGE_PATHS:
        resp = dashboard_client.get(route)
        assert resp.status_code == 200, f"Route {route} failed"
        html = resp.text
        assert "Ciencia Bolivia" in html

        # Zero badge/tag/pill UI classes
        assert re.search(r'\bclass="[^"]*\b(badge|tag|pill)\b', html) is None

        # Every heading, nav link, and KPI label must stay 1-2 words max
        for tag in ("h1", "h2", "h3"):
            for match in re.findall(rf"<{tag}[^>]*>(.*?)</{tag}>", html, flags=re.DOTALL):
                words = _strip_tags(match).split()
                assert 1 <= len(words) <= 2, f"{route} <{tag}> exceeded 2 words: {words}"

        for match in re.findall(r'class="nav-link[^"]*"[^>]*>(.*?)</a>', html, flags=re.DOTALL):
            words = _strip_tags(match).split()
            assert 1 <= len(words) <= 2, f"{route} nav-link exceeded 2 words: {words}"

        for match in re.findall(r'class="kpi-label[^"]*"[^>]*>(.*?)</span>', html, flags=re.DOTALL):
            words = _strip_tags(match).split()
            assert 1 <= len(words) <= 2, f"{route} kpi-label exceeded 2 words: {words}"

        for asset in re.findall(r'/_astro/[A-Za-z0-9._-]+', html):
            asset_urls.add(asset)

    assert len(asset_urls) >= 5
    for asset in sorted(asset_urls):
        r_asset = dashboard_client.get(asset)
        assert r_asset.status_code == 200, f"Missing Astro asset {asset}"
        assert len(r_asset.text) > 0
        if asset.endswith(".css"):
            assert "linear-gradient" not in r_asset.text
            assert "box-shadow" not in r_asset.text

    # Panorama must have 5 KPIs (no connector count), pagination controls, and dashed-line legend
    panorama_html = dashboard_client.get("/").text
    assert 'data-ojs-cell="true"' in panorama_html
    assert len(re.findall(r'class="kpi-item"', panorama_html)) == 5
    assert 'id="kpi-sources"' not in panorama_html
    assert "Conectores OKF" not in panorama_html
    assert 'id="works-prev"' in panorama_html
    assert 'id="works-next"' in panorama_html
    assert 'id="works-page-info"' in panorama_html
    assert 'id="works-page-size"' in panorama_html
    ojs_blocks = [
        base64.b64decode(b64).decode("utf-8")
        for b64 in re.findall(r'data-ojs-code="([^"]+)"', panorama_html)
    ]
    decoded_ojs = "\n".join(ojs_blocks)
    assert "Acceso abierto (OA)" in decoded_ojs
    assert "legend-line-dashed" in decoded_ojs
    assert "ojs-chart-host" in decoded_ojs
    assert "plotWidth" in decoded_ojs

    assert 'data-ojs-cell="true"' in dashboard_client.get("/instituciones").text
    collab_html = dashboard_client.get("/colaboracion").text
    assert 'data-ojs-cell="true"' in collab_html
    assert 'id="collab-q"' in collab_html
    assert 'id="collab-region"' in collab_html

    # Buscador must include Google, Google Académico, interactive institution/partner selectors, and profile panel
    buscador_html = dashboard_client.get("/buscador").text
    assert 'id="fed-google"' in buscador_html
    assert 'id="fed-scholar"' in buscador_html
    assert 'id="fed-inst"' in buscador_html
    assert 'id="fed-partner"' in buscador_html
    assert 'id="fed-profile"' in buscador_html
    assert 'id="fed-sentinel"' in buscador_html
    assert 'id="fed-load-status"' in buscador_html
    assert 'id="fed-load-more"' in buscador_html
    assert "Google Académico" in buscador_html
    assert 'id="fed-offline" type="checkbox">' in buscador_html or 'id="fed-offline" type="checkbox"/>' in buscador_html

    # Built JS assets (entrypoints + imported shared chunks like ojs.*.js) must include
    # Google, Google Académico, canonical OpenAlex URL, and DOI normalization
    js_texts: list[str] = []
    extra_chunks: set[str] = set()
    for asset in sorted(asset_urls):
        if asset.endswith(".js"):
            txt = dashboard_client.get(asset).text
            js_texts.append(txt)
            for chunk in re.findall(r'\./([A-Za-z0-9._-]+\.js)', txt):
                extra_chunks.add(f"/_astro/{chunk}")
    for chunk_url in sorted(extra_chunks - asset_urls):
        r_chunk = dashboard_client.get(chunk_url)
        assert r_chunk.status_code == 200, f"Missing imported chunk {chunk_url}"
        js_texts.append(r_chunk.text)

    js_bundle = "\n".join(js_texts)
    assert "https://www.google.com/search?q=" in js_bundle
    assert "https://scholar.google.com/scholar?q=" in js_bundle
    assert "https://openalex.org/" in js_bundle
    assert "https://doi.org/" in js_bundle
    assert "Google Académico" in js_bundle
    assert "openalex.org/works/W" not in js_bundle
    assert "IntersectionObserver" in js_bundle

    r_viz = dashboard_client.get("/viz.html")
    assert r_viz.status_code == 200
    assert "ODKN Graph" in r_viz.text

    r_data = dashboard_client.get("/data/dashboard_summary.json")
    assert r_data.status_code == 200
    assert r_data.json()["kpis"]["total_works"] == 2780

    # Path traversal blocked
    assert dashboard_client.get("/data/../llms.txt").status_code in {403, 404}
    assert dashboard_client.get("/_astro/../server.py").status_code in {403, 404}


def test_health_and_summary_schema(dashboard_client: TestClient) -> None:
    health = dashboard_client.get("/api/health")
    assert health.status_code == 200
    h_json = health.json()
    assert h_json["status"] == "ok"
    assert h_json["odkn_version"] == "0.4"
    assert h_json["okf_version"] == "0.3"
    assert h_json["astro_built"] is True
    assert h_json["data_available"] is True
    assert h_json["viz_available"] is True
    assert set(h_json["sources"]) == {
        "openalex",
        "arxiv",
        "crossref",
        "semantic_scholar",
        "europepmc",
        "scielo",
        "orcid",
    }

    summary = dashboard_client.get("/api/summary")
    assert summary.status_code == 200
    s_json = summary.json()
    for key in (
        "kpis",
        "annual_trends",
        "institutions",
        "collaborations",
        "topics",
        "recent_works",
        "sources_coverage",
        "provenance",
    ):
        assert key in s_json


def test_analytics_endpoints_and_filters(dashboard_client: TestClient) -> None:
    r_inst = dashboard_client.get("/api/institutions?limit=10&sort_by=works_count&department=La%20Paz&q=UMSA")
    assert r_inst.status_code == 200
    inst_data = r_inst.json()
    assert inst_data["total"] == 1
    assert inst_data["institutions"][0]["short_name"] == "UMSA"

    r_trends = dashboard_client.get("/api/trends?year_from=2020&year_to=2024")
    assert r_trends.status_code == 200
    years = [row["year"] for row in r_trends.json()["trends"]]
    assert years == [2020, 2024]

    r_collab = dashboard_client.get("/api/collaborations?limit=5")
    assert r_collab.status_code == 200
    assert r_collab.json()["total"] == 2

    r_topics = dashboard_client.get("/api/topics?limit=5")
    assert r_topics.status_code == 200
    assert r_topics.json()["total"] == 1

    r_works = dashboard_client.get("/api/works?q=litio&oa_only=true&limit=10")
    assert r_works.status_code == 200
    works_data = r_works.json()
    assert works_data["total"] == 1
    assert works_data["works"][0]["is_open_access"] is True

    r_page1 = dashboard_client.get("/api/works?page=1&page_size=1")
    assert r_page1.status_code == 200
    p1 = r_page1.json()
    assert p1["total"] == 2
    assert p1["page"] == 1
    assert p1["page_size"] == 1
    assert p1["total_pages"] == 2
    assert len(p1["works"]) == 1

    r_page2 = dashboard_client.get("/api/works?page=2&page_size=1")
    assert r_page2.status_code == 200
    p2 = r_page2.json()
    assert p2["page"] == 2
    assert len(p2["works"]) == 1
    assert p2["works"][0]["work_id"] != p1["works"][0]["work_id"]


def test_federated_search_endpoint_offline(dashboard_client: TestClient) -> None:
    r_search = dashboard_client.get(
        "/api/search?q=bolivia&sources=openalex,arxiv,crossref,semantic_scholar,europepmc,scielo,orcid&limit=5&offline=true"
    )
    assert r_search.status_code == 200
    payload = r_search.json()
    assert payload["query"] == "bolivia"
    assert payload["cached"] is True
    assert len(payload["sources_queried"]) == 7
    assert "total_raw" in payload
    assert "total_deduped" in payload
    assert isinstance(payload["works"], list)
    assert isinstance(payload["researchers"], list)
    if payload["works"]:
        assert "bibtex" in payload["works"][0]
        assert "okf_markdown" in payload["works"][0]
        assert "odkn_markdown" in payload["works"][0]
        assert payload["works"][0]["odkn_markdown"] == payload["works"][0]["okf_markdown"]
        assert "type: Reference" in payload["works"][0]["odkn_markdown"]
        assert "TLP:CLEAR" in payload["works"][0]["odkn_markdown"]

    r_p1 = dashboard_client.get("/api/search?q=bolivia&sources=openalex&offline=true&page=1&page_size=2")
    assert r_p1.status_code == 200
    p1 = r_p1.json()
    assert p1["page"] == 1
    assert p1["page_size"] == 2
    assert "has_more" in p1
    assert len(p1["works"]) <= 2

    r_p2 = dashboard_client.get("/api/search?q=bolivia&sources=openalex&offline=true&page=2&page_size=2")
    assert r_p2.status_code == 200
    p2 = r_p2.json()
    assert p2["page"] == 2
    assert p2["page_size"] == 2
    if p1["works"] and p2["works"]:
        assert p1["works"][0]["title"] != p2["works"][0]["title"]


def test_okf_catalog_endpoint(dashboard_client: TestClient) -> None:
    r_odkn = dashboard_client.get("/api/odkn/catalog")
    assert r_odkn.status_code == 200
    cat = r_odkn.json()

    r_okf = dashboard_client.get("/api/okf/catalog")
    assert r_okf.status_code == 200
    assert r_okf.json() == cat

    assert cat["odkn_version"] == "0.4"
    assert cat["okf_version"] == "0.3"
    assert cat["viz_available"] is True
    assert cat["manifest_available"] is True
    assert "OpenAlex" in cat["llms_txt"]
    assert isinstance(cat["mcp_config"], dict)
    assert len(cat["connectors"]) == 1
    conn = cat["connectors"][0]
    assert conn["slug"] == "openalex"
    assert conn["type"] == "API Endpoint"
    assert conn["tlp"] == "TLP:CLEAR"
    assert conn["access_kinds"] == ["data-service"]
    assert conn["access_tier"] == "L0"
    assert "openapi/3.1.0" in conn["contracts"]
    assert "https://www.wikidata.org/wiki/Q107507571" in conn["skos"]
    assert "tags" not in conn

    assert len(cat["datasets"]) == 1
    ds = cat["datasets"][0]
    assert ds["type"] == "Dataset"
    assert ds["tlp"] == "TLP:CLEAR"
    assert ds["access_kinds"] == ["tabular-descriptor"]
    assert ds["access_tier"] == "L0"
    assert "tags" not in ds

    wk_odkn = dashboard_client.get("/.well-known/odkn.json")
    assert wk_odkn.status_code == 200
    wk_okf = dashboard_client.get("/.well-known/okf.json")
    assert wk_okf.status_code == 200
    assert wk_odkn.json() == wk_okf.json()
    assert wk_odkn.json()["odkn_version"] == "0.4"
    assert wk_odkn.json()["okf_version"] == "0.3"


def test_invalid_queries_rejected(dashboard_client: TestClient) -> None:
    assert dashboard_client.get("/api/search?q=").status_code == 400
    assert dashboard_client.get("/api/search?q=litio&sources=nonexistent").status_code == 400
    assert dashboard_client.get("/api/institutions?sort_by=drop_table").status_code == 400
    assert dashboard_client.get("/api/trends?year_from=2025&year_to=2020").status_code == 400
    assert dashboard_client.get("/api/works?year_from=2025&year_to=2020").status_code == 400


def test_real_repo_bundle_and_dist() -> None:
    """Verify the real repository data/, viz.html, ODKN sidecars, and built Astro bundle work end-to-end."""
    client = TestClient(create_app())
    health = client.get("/api/health").json()
    assert health["astro_built"] is True
    assert health["data_available"] is True
    assert health["viz_available"] is True
    assert health["odkn_version"] == "0.4"
    assert health["okf_version"] == "0.3"

    summary = client.get("/api/summary")
    assert summary.status_code == 200
    assert summary.json()["kpis"]["total_works"] > 0

    catalog = client.get("/api/odkn/catalog").json()
    assert catalog == client.get("/api/okf/catalog").json()
    assert len(catalog["connectors"]) == 8
    assert len(catalog["datasets"]) == 5
    assert any(d["slug"] == "bolivia-annual" for d in catalog["datasets"])
    assert len(catalog["concepts"]) == 4
    assert len(catalog["computations"]) == 3
    assert len(catalog["metrics"]) == 1
    assert catalog["layers"] == {
        "layer1_knowledge": 21,
        "layer2_access": 13,
        "layer3_policy": 13,
        "drift_profiles": 5,
    }
    assert catalog["manifest_concepts_count"] == 21

    wk_odkn = client.get("/.well-known/odkn.json").json()
    assert wk_odkn == client.get("/.well-known/okf.json").json()
    assert len(wk_odkn["concepts"]) == 21

    dist_summary = client.get("/data/dashboard_summary.json")
    assert dist_summary.status_code == 200
    assert "openalex.org/works/W" not in dist_summary.text
    assert dist_summary.json()["kpis"]["total_works"] == summary.json()["kpis"]["total_works"]

    collabs = client.get("/api/collaborations?limit=50").json()["collaborations"]
    assert len(collabs) > 0
    assert all(c["region"] != "Internacional" for c in collabs)

    root_html = client.get("/").text
    assert '<meta name="app-base" content="/"' in root_html


def test_github_pages_sync_and_workflows(tmp_path: Path) -> None:
    """Verify static GitHub Pages asset sync and valid workflow definitions."""
    import yaml

    from scripts.sync_pages_assets import sync_pages_assets

    out_pub = tmp_path / "public"
    report = sync_pages_assets(repo_root=REPO_ROOT, public_dir=out_pub)
    assert report["connectors_count"] == 8
    assert report["datasets_count"] == 5
    assert report["concepts_count"] == 4
    assert report["computations_count"] == 3
    assert report["metrics_count"] == 1
    assert report["manifest_concepts_count"] == 21
    assert (out_pub / ".nojekyll").is_file()
    assert (out_pub / "viz.html").is_file()
    assert (out_pub / "llms.txt").is_file()
    assert (out_pub / "data" / "dashboard_summary.json").is_file()
    assert (out_pub / "data" / "odkn_catalog.json").is_file()
    assert (out_pub / "data" / "okf_catalog.json").is_file()
    assert (out_pub / ".well-known" / "odkn.json").is_file()
    assert (out_pub / ".well-known" / "okf.json").is_file()

    expected_layers = {
        "layer1_knowledge": 21,
        "layer2_access": 13,
        "layer3_policy": 13,
        "drift_profiles": 5,
    }
    odkn_cat = json.loads((out_pub / "data" / "odkn_catalog.json").read_text(encoding="utf-8"))
    okf_cat = json.loads((out_pub / "data" / "okf_catalog.json").read_text(encoding="utf-8"))
    assert odkn_cat == okf_cat
    assert odkn_cat["odkn_version"] == "0.4"
    assert odkn_cat["okf_version"] == "0.3"
    assert odkn_cat["layers"] == expected_layers
    assert len(odkn_cat["connectors"]) == 8
    assert len(odkn_cat["datasets"]) == 5
    assert all(c["tlp"] == "TLP:CLEAR" and c["access_tier"] == "L0" for c in odkn_cat["connectors"])
    assert all(d["tlp"] == "TLP:CLEAR" and d["access_tier"] == "L0" for d in odkn_cat["datasets"])

    assert (REPO_ROOT / "dashboard" / "public" / ".nojekyll").is_file()
    pub_odkn_path = REPO_ROOT / "dashboard" / "public" / "data" / "odkn_catalog.json"
    assert pub_odkn_path.is_file()
    pub_odkn_cat = json.loads(pub_odkn_path.read_text(encoding="utf-8"))
    assert pub_odkn_cat["layers"] == expected_layers
    assert (REPO_ROOT / "dashboard" / "public" / "data" / "okf_catalog.json").is_file()
    assert (REPO_ROOT / "dashboard" / "public" / ".well-known" / "odkn.json").is_file()
    assert (REPO_ROOT / "dashboard" / "public" / ".well-known" / "okf.json").is_file()

    wk_odkn = json.loads((out_pub / ".well-known" / "odkn.json").read_text(encoding="utf-8"))
    wk_okf = json.loads((out_pub / ".well-known" / "okf.json").read_text(encoding="utf-8"))
    assert wk_odkn == wk_okf
    assert wk_odkn["odkn_version"] == "0.4"
    assert wk_odkn["okf_version"] == "0.3"
    assert len(wk_odkn["concepts"]) == 21
    assert wk_odkn["catalog"]["site_url"] == "https://andres-chirinos.github.io/ciencia/"
    assert wk_odkn["catalog"]["manifest_json"] == "https://andres-chirinos.github.io/ciencia/.well-known/odkn.json"
    assert wk_odkn["catalog"]["llms_txt"] == "https://andres-chirinos.github.io/ciencia/llms.txt"

    deploy_raw = (REPO_ROOT / ".github" / "workflows" / "deploy-pages.yml").read_text(encoding="utf-8")
    assert "https://andres-chirinos.github.io" in deploy_raw
    assert "/ciencia/" in deploy_raw
    deploy_wf = yaml.safe_load(deploy_raw)
    assert "jobs" in deploy_wf and "build" in deploy_wf["jobs"] and "deploy" in deploy_wf["jobs"]
    ci_raw = (REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert "odkn validate" in ci_raw
    ci_wf = yaml.safe_load(ci_raw)
    assert "jobs" in ci_wf and "test-and-build" in ci_wf["jobs"]
