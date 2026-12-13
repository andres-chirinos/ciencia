"""FastAPI server for Observatorio Ciencia Bolivia (Astro + OJS + DuckDB + Federated Search)."""

from __future__ import annotations

import argparse
import json
import math
import mimetypes
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import uvicorn
import yaml
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse

DASHBOARD_DIR = Path(__file__).resolve().parent
REPO_ROOT = DASHBOARD_DIR.parent
SRC_DIR = REPO_ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

ALLOWED_SOURCES = (
    "openalex",
    "arxiv",
    "crossref",
    "semantic_scholar",
    "europepmc",
    "scielo",
    "orcid",
)

ALLOWED_INSTITUTION_SORTS = {
    "works_count",
    "cited_by_count",
    "oa_works_count",
    "avg_citations",
    "oa_rate",
    "h_index_est",
    "name",
    "rank",
}

ASTRO_ROUTES = ("", "instituciones", "colaboracion", "buscador", "catalogo")


DEFAULT_PREFIXES: dict[str, str] = {
    "wd": "https://www.wikidata.org/wiki/",
    "ror": "https://ror.org/",
    "dct": "http://purl.org/dc/terms/",
    "dcat": "http://www.w3.org/ns/dcat#",
    "skos": "http://www.w3.org/2004/02/skos/core#",
    "prov": "http://www.w3.org/ns/prov#",
}

ODKN_VERSION = "0.4"
DEFAULT_OKF_VERSION = "0.3"


def _utc_now_iso() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _read_json_file(path: Path) -> dict[str, Any] | None:
    """Safely load a JSON object file if it exists."""
    if not path.is_file():
        return None
    try:
        parsed = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return parsed if isinstance(parsed, dict) else None


def _parse_markdown_frontmatter(path: Path) -> dict[str, Any]:
    """Parse YAML frontmatter from an OKF/ODKN markdown file."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {"slug": path.stem, "title": path.stem}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {"slug": path.stem, "title": path.stem}
    try:
        meta = yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError:
        meta = {}
    if not isinstance(meta, dict):
        meta = {}
    meta.setdefault("slug", path.stem)
    meta.setdefault("title", path.stem)
    return meta


def _expand_curie(ref: str, prefixes: dict[str, str]) -> str:
    """Expand a declared CURIE prefix (e.g. wd:Q750) into an HTTP(S) IRI."""
    clean = ref.strip()
    if clean.startswith(("http://", "https://")):
        return clean
    if ":" in clean:
        prefix, rest = clean.split(":", 1)
        base = prefixes.get(prefix)
        if base:
            return f"{base}{rest}"
    return clean


def _parse_root_bundle_meta(root: Path) -> dict[str, Any]:
    """Read bundle-level ODKN v0.4 / OKF v0.3 metadata from root index.md."""
    index_path = root / "index.md"
    meta = _parse_markdown_frontmatter(index_path) if index_path.is_file() else {}
    x_odkn = meta.get("x-odkn") if isinstance(meta.get("x-odkn"), dict) else {}
    raw_prefixes = x_odkn.get("prefixes") if isinstance(x_odkn.get("prefixes"), dict) else {}
    prefixes = {**DEFAULT_PREFIXES, **{str(k): str(v) for k, v in raw_prefixes.items()}}
    return {
        "okf_version": str(meta.get("okf_version") or DEFAULT_OKF_VERSION),
        "title": str(meta.get("title") or "Ciencia Abierta Bolivia"),
        "description": str(meta.get("description") or ""),
        "license": str(meta.get("license") or "CC-BY-4.0"),
        "base_uri": str(x_odkn.get("base_uri") or "https://andres-chirinos.github.io/ciencia/"),
        "tlp_ceiling": str(x_odkn.get("tlp_ceiling") or "TLP:CLEAR"),
        "trust_policy": str(x_odkn.get("trust_policy") or "gradual"),
        "prefixes": prefixes,
    }


def _extract_tlp(meta: dict[str, Any], default_tlp: str = "TLP:CLEAR") -> str:
    """Extract FIRST TLP 2.0 classification from frontmatter tags without exposing raw tags."""
    raw_tags = meta.get("tags")
    if isinstance(raw_tags, list):
        for item in raw_tags:
            val = str(item).strip()
            if val.upper().startswith("TLP:"):
                return val.upper()
    return default_tlp


def _extract_skos_urls(
    meta: dict[str, Any],
    relations: list[dict[str, Any]],
    prefixes: dict[str, str],
) -> list[str]:
    """Extract expanded Wikidata/SKOS HTTP URLs from x-odkn.relations and legacy skos fields."""
    urls: list[str] = []

    def _add(candidate: str) -> None:
        expanded = _expand_curie(candidate, prefixes)
        if expanded.startswith(("http://", "https://")) and expanded not in urls:
            urls.append(expanded)

    for rel in relations:
        if not isinstance(rel, dict):
            continue
        ref = rel.get("ref")
        if not isinstance(ref, str) or not ref.strip():
            continue
        predicate = str(rel.get("predicate") or "")
        if ref.startswith("wd:") or "wikidata.org/wiki/" in ref or predicate.startswith("skos:"):
            _add(ref)

    legacy_skos = meta.get("skos")
    if isinstance(legacy_skos, str) and legacy_skos.strip():
        _add(legacy_skos)
    elif isinstance(legacy_skos, list):
        for item in legacy_skos:
            if isinstance(item, str) and item.strip():
                _add(item)

    return urls


def _collect_odkn_nodes(
    root: Path,
    subdir: str,
    root_meta: dict[str, Any],
) -> list[dict[str, Any]]:
    """Collect structured ODKN v0.4 node summaries enriched with .odkn/ Layer 2/3 sidecars."""
    directory = root / subdir
    if not directory.is_dir():
        return []
    prefixes = root_meta.get("prefixes") or DEFAULT_PREFIXES
    default_license = str(root_meta.get("license") or "CC-BY-4.0")
    default_tlp = str(root_meta.get("tlp_ceiling") or "TLP:CLEAR")
    nodes: list[dict[str, Any]] = []

    for md_path in sorted(directory.glob("*.md")):
        if md_path.name in {"index.md", "log.md", "README.md"}:
            continue
        meta = _parse_markdown_frontmatter(md_path)
        concept_id = f"{subdir}/{md_path.stem}"
        x_odkn = meta.get("x-odkn") if isinstance(meta.get("x-odkn"), dict) else {}

        raw_contracts = x_odkn.get("contracts")
        if not isinstance(raw_contracts, list):
            raw_contracts = meta.get("contracts") if isinstance(meta.get("contracts"), list) else []
        contract_standards: list[str] = []
        for c in raw_contracts:
            if isinstance(c, dict):
                label = c.get("standard") or c.get("type")
                if label and str(label) not in contract_standards:
                    contract_standards.append(str(label))

        metadata_list = x_odkn.get("metadata") if isinstance(x_odkn.get("metadata"), list) else []
        distributions = x_odkn.get("distributions") if isinstance(x_odkn.get("distributions"), list) else []
        coverage = x_odkn.get("coverage") if isinstance(x_odkn.get("coverage"), dict) else {}
        lineage = x_odkn.get("lineage") if isinstance(x_odkn.get("lineage"), list) else []
        relations = x_odkn.get("relations") if isinstance(x_odkn.get("relations"), list) else []
        labels = x_odkn.get("labels") if isinstance(x_odkn.get("labels"), dict) else {}

        license_val = str(meta.get("license") or "")
        if not license_val:
            for item in metadata_list:
                if isinstance(item, dict) and item.get("license"):
                    license_val = str(item["license"])
                    break
        if not license_val:
            license_val = default_license

        skos_urls = _extract_skos_urls(meta, relations, prefixes)

        access_doc = _read_json_file(root / ".odkn" / "access" / f"{concept_id}.access.json")
        access_kinds: list[str] = []
        if access_doc and isinstance(access_doc.get("resources"), list):
            for res in access_doc["resources"]:
                if isinstance(res, dict) and res.get("access_kind"):
                    kind = str(res["access_kind"])
                    if kind not in access_kinds:
                        access_kinds.append(kind)

        policy_doc = _read_json_file(root / ".odkn" / "policy" / f"{concept_id}.policy.json")
        access_tier = ""
        if policy_doc and policy_doc.get("access_tier_hint"):
            access_tier = str(policy_doc["access_tier_hint"])

        drift_doc = _read_json_file(root / ".odkn" / "drift" / f"{concept_id}.json")
        drift_status = str(drift_doc.get("status") or "") if drift_doc else ""

        nodes.append(
            {
                "id": concept_id,
                "slug": md_path.stem,
                "path": f"{subdir}/{md_path.name}",
                "type": meta.get("type", "Concept"),
                "title": meta.get("title", md_path.stem),
                "description": meta.get("description", ""),
                "status": meta.get("status", "stable"),
                "resource": meta.get("resource", ""),
                "license": license_val,
                "tlp": _extract_tlp(meta, default_tlp=default_tlp),
                "skos": skos_urls,
                "contracts": contract_standards,
                "metadata": metadata_list,
                "distributions": distributions,
                "coverage": coverage,
                "lineage": lineage,
                "relations": relations,
                "labels": labels,
                "access_kinds": access_kinds,
                "access_tier": access_tier,
                "access_tier_hint": access_tier,
                "drift_status": drift_status,
            }
        )
    return nodes


def _build_catalog(root: Path) -> dict[str, Any]:
    """Assemble the complete ODKN v0.4 / OKF v0.3 bundle catalog payload."""
    root_meta = _parse_root_bundle_meta(root)
    llms_path = root / "llms.txt"
    mcp_path = root / "mcp_config.example.json"
    viz_path = root / "viz.html"

    llms_txt = llms_path.read_text(encoding="utf-8") if llms_path.is_file() else ""
    mcp_config = _read_json_file(mcp_path)
    manifest_doc = _read_json_file(root / ".odkn" / "manifest.json")

    connectors = _collect_odkn_nodes(root, "connectors", root_meta)
    datasets = _collect_odkn_nodes(root, "datasets", root_meta)
    concepts = _collect_odkn_nodes(root, "concepts", root_meta)
    computations = _collect_odkn_nodes(root, "computations", root_meta)
    metrics = _collect_odkn_nodes(root, "metrics", root_meta)

    access_dir = root / ".odkn" / "access"
    policy_dir = root / ".odkn" / "policy"
    drift_dir = root / ".odkn" / "drift"
    access_count = len(list(access_dir.rglob("*.access.json"))) if access_dir.is_dir() else 0
    policy_count = len(list(policy_dir.rglob("*.policy.json"))) if policy_dir.is_dir() else 0
    drift_count = (
        len([p for p in drift_dir.rglob("*.json") if p.name != "_run.json"])
        if drift_dir.is_dir()
        else 0
    )

    return {
        "odkn_version": ODKN_VERSION,
        "okf_version": root_meta["okf_version"],
        "bundle": {
            "title": root_meta["title"],
            "description": root_meta["description"],
            "license": root_meta["license"],
            "base_uri": root_meta["base_uri"],
            "tlp_ceiling": root_meta["tlp_ceiling"],
            "trust_policy": root_meta["trust_policy"],
        },
        "viz_available": viz_path.is_file(),
        "manifest_available": manifest_doc is not None,
        "manifest_concepts_count": (
            len(manifest_doc.get("concepts", []))
            if manifest_doc and isinstance(manifest_doc.get("concepts"), list)
            else 0
        ),
        "llms_txt": llms_txt,
        "mcp_config": mcp_config,
        "layers": {
            "layer1_knowledge": len(connectors) + len(datasets) + len(concepts) + len(computations) + len(metrics),
            "layer2_access": access_count,
            "layer3_policy": policy_count,
            "drift_profiles": drift_count,
        },
        "connectors": connectors,
        "datasets": datasets,
        "concepts": concepts,
        "computations": computations,
        "metrics": metrics,
    }


def _build_well_known(root: Path) -> dict[str, Any]:
    """Build RFC 8615 /.well-known/odkn.json discovery document from .odkn/manifest.json."""
    root_meta = _parse_root_bundle_meta(root)
    manifest_doc = _read_json_file(root / ".odkn" / "manifest.json")
    payload: dict[str, Any] = (
        dict(manifest_doc)
        if manifest_doc is not None
        else {
            "schema_version": DEFAULT_OKF_VERSION,
            "generated_at": _utc_now_iso(),
            "concepts": [],
        }
    )
    payload.setdefault("schema_version", DEFAULT_OKF_VERSION)
    payload["odkn_version"] = ODKN_VERSION
    payload["okf_version"] = root_meta["okf_version"]
    payload["protocol"] = f"ODKN v{ODKN_VERSION} / OKF v{root_meta['okf_version']}"
    payload["service"] = {
        "name": "ciencia-bolivia-dashboard",
        "title": root_meta["title"],
        "description": root_meta["description"],
        "license": root_meta["license"],
        "base_uri": root_meta["base_uri"],
        "tlp_ceiling": root_meta["tlp_ceiling"],
        "catalog_endpoint": "/api/odkn/catalog",
        "well_known_endpoint": "/.well-known/odkn.json",
        "viz_endpoint": "/viz.html",
    }
    return payload


def _enrich_search_payload(response_obj: Any) -> dict[str, Any]:
    """Convert SearchResponse (or dict) into JSON payload with BibTeX and ODKN/OKF Markdown."""
    if hasattr(response_obj, "to_dict"):
        payload = response_obj.to_dict()
        raw_works = getattr(response_obj, "works", [])
        enriched_works: list[dict[str, Any]] = []
        for idx, work_dict in enumerate(payload.get("works", [])):
            enriched = dict(work_dict)
            if idx < len(raw_works):
                work_obj = raw_works[idx]
                if hasattr(work_obj, "to_bibtex"):
                    enriched["bibtex"] = work_obj.to_bibtex()
                if hasattr(work_obj, "to_okf_markdown"):
                    md = work_obj.to_okf_markdown()
                    enriched["okf_markdown"] = md
                    enriched["odkn_markdown"] = md
                elif hasattr(work_obj, "to_odkn_markdown"):
                    md = work_obj.to_odkn_markdown()
                    enriched["okf_markdown"] = md
                    enriched["odkn_markdown"] = md
            enriched_works.append(enriched)
        payload["works"] = enriched_works
        return payload
    if isinstance(response_obj, dict):
        return response_obj
    return {"query": "", "works": [], "researchers": [], "errors": {}}


def create_app(
    data_dir: Path | None = None,
    repo_root: Path | None = None,
    analytics: Any = None,
    searcher: Any = None,
) -> FastAPI:
    """Create and configure the FastAPI dashboard application."""
    root = Path(repo_root) if repo_root else REPO_ROOT
    resolved_data_dir = Path(data_dir) if data_dir else root / "data"
    resolved_dashboard_dir = root / "dashboard" if (root / "dashboard").is_dir() else DASHBOARD_DIR
    resolved_dist_dir = resolved_dashboard_dir / "dist"

    app = FastAPI(
        title="Ciencia Bolivia — Observatorio de Ciencia Abierta (ODKN v0.4)",
        version="0.3.0",
        description="REST API y explorador Astro + OJS sobre producción científica de Bolivia, catálogo ODKN v0.4 (OKF v0.3) y búsqueda bibliográfica federada.",
    )

    def get_analytics() -> Any:
        if analytics is not None:
            return analytics
        if getattr(app.state, "analytics", None) is None:
            from biblio_okf.bolivia_analytics import BoliviaScienceAnalytics

            app.state.analytics = BoliviaScienceAnalytics(data_dir=resolved_data_dir)
        return app.state.analytics

    def get_searcher() -> Any:
        if searcher is not None:
            return searcher
        if getattr(app.state, "searcher", None) is None:
            from biblio_okf.federated import FederatedSearcher

            app.state.searcher = FederatedSearcher()
        return app.state.searcher

    def _serve_astro_page(slug: str) -> FileResponse:
        candidates = (
            [resolved_dist_dir / "index.html"]
            if not slug
            else [
                resolved_dist_dir / slug / "index.html",
                resolved_dist_dir / f"{slug}.html",
            ]
        )
        for target in candidates:
            if target.is_file():
                return FileResponse(target, media_type="text/html; charset=utf-8")
        raise HTTPException(
            status_code=404,
            detail=f"Built Astro page not found for '/{slug}'. Run 'npm run build' in dashboard/.",
        )

    @app.get("/")
    def serve_index() -> FileResponse:
        return _serve_astro_page("")

    @app.get("/instituciones")
    @app.get("/instituciones/")
    def serve_instituciones() -> FileResponse:
        return _serve_astro_page("instituciones")

    @app.get("/colaboracion")
    @app.get("/colaboracion/")
    def serve_colaboracion() -> FileResponse:
        return _serve_astro_page("colaboracion")

    @app.get("/buscador")
    @app.get("/buscador/")
    def serve_buscador() -> FileResponse:
        return _serve_astro_page("buscador")

    @app.get("/catalogo")
    @app.get("/catalogo/")
    def serve_catalogo() -> FileResponse:
        return _serve_astro_page("catalogo")

    @app.get("/_astro/{file_path:path}")
    def serve_astro_asset(file_path: str) -> FileResponse:
        astro_dir = (resolved_dist_dir / "_astro").resolve()
        candidate = (astro_dir / file_path).resolve()
        if not candidate.is_relative_to(astro_dir):
            raise HTTPException(status_code=403, detail="Invalid asset path")
        if not candidate.is_file():
            raise HTTPException(status_code=404, detail="Astro asset not found")
        media_type, _ = mimetypes.guess_type(str(candidate))
        return FileResponse(candidate, media_type=media_type)

    @app.get("/viz.html")
    def serve_viz() -> FileResponse:
        viz_path = root / "viz.html"
        if not viz_path.is_file():
            raise HTTPException(
                status_code=404,
                detail="viz.html not found; generate ODKN bundle visualization first.",
            )
        return FileResponse(viz_path, media_type="text/html; charset=utf-8")

    @app.get("/data/{file_path:path}")
    def serve_data_file(file_path: str) -> FileResponse:
        base = resolved_data_dir.resolve()
        candidate = (base / file_path).resolve()
        if not candidate.is_relative_to(base):
            raise HTTPException(status_code=403, detail="Invalid data path")
        if candidate.is_file():
            return FileResponse(candidate)
        dist_data_base = (resolved_dist_dir / "data").resolve()
        dist_candidate = (dist_data_base / file_path).resolve()
        if dist_candidate.is_relative_to(dist_data_base) and dist_candidate.is_file():
            return FileResponse(dist_candidate)
        raise HTTPException(status_code=404, detail="Data file not found")

    @app.get("/api/health")
    def api_health() -> dict[str, Any]:
        summary_file = resolved_data_dir / "dashboard_summary.json"
        viz_file = root / "viz.html"
        return {
            "status": "ok",
            "service": "biblio-okf-dashboard",
            "odkn_version": ODKN_VERSION,
            "okf_version": _parse_root_bundle_meta(root)["okf_version"],
            "astro_built": (resolved_dist_dir / "index.html").is_file(),
            "data_available": summary_file.is_file() or (resolved_data_dir / "bolivia_works.parquet").is_file(),
            "viz_available": viz_file.is_file(),
            "sources": list(ALLOWED_SOURCES),
            "timestamp": _utc_now_iso(),
        }

    @app.get("/api/summary")
    def api_summary() -> JSONResponse:
        try:
            payload = get_analytics().get_summary()
            return JSONResponse(content=payload)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    @app.get("/api/institutions")
    def api_institutions(
        limit: int = Query(default=25, ge=1, le=200),
        sort_by: str = Query(default="works_count"),
        department: str = Query(default=""),
        q: str = Query(default=""),
    ) -> dict[str, Any]:
        if sort_by not in ALLOWED_INSTITUTION_SORTS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid sort_by '{sort_by}'. Allowed: {sorted(ALLOWED_INSTITUTION_SORTS)}",
            )
        try:
            rows = get_analytics().get_institutions(limit=200 if (department or q) else limit, sort_by=sort_by)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        if department:
            dept_low = department.strip().lower()
            rows = [r for r in rows if dept_low in str(r.get("department", "")).lower()]
        if q:
            q_low = q.strip().lower()
            rows = [
                r
                for r in rows
                if q_low in str(r.get("name", "")).lower()
                or q_low in str(r.get("short_name", "")).lower()
                or q_low in str(r.get("acronym", "")).lower()
                or q_low in str(r.get("department", "")).lower()
            ]
        sliced = rows[:limit]
        return {"institutions": sliced, "total": len(sliced), "sort_by": sort_by}

    @app.get("/api/trends")
    def api_trends(
        year_from: int = Query(default=2010, ge=1900, le=2100),
        year_to: int = Query(default=2026, ge=1900, le=2100),
    ) -> dict[str, Any]:
        if year_from > year_to:
            raise HTTPException(status_code=400, detail="year_from cannot be greater than year_to")
        try:
            rows = get_analytics().get_annual_trends(year_from=year_from, year_to=year_to)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return {"trends": rows, "year_from": year_from, "year_to": year_to}

    @app.get("/api/collaborations")
    def api_collaborations(limit: int = Query(default=20, ge=1, le=200)) -> dict[str, Any]:
        try:
            rows = get_analytics().get_collaborations(limit=limit)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return {"collaborations": rows, "total": len(rows)}

    @app.get("/api/topics")
    def api_topics(limit: int = Query(default=15, ge=1, le=200)) -> dict[str, Any]:
        try:
            rows = get_analytics().get_topics(limit=limit)
        except FileNotFoundError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return {"topics": rows, "total": len(rows)}

    @app.get("/api/works")
    def api_works(
        q: str = Query(default=""),
        institution: str = Query(default=""),
        topic: str = Query(default=""),
        year_from: int | None = Query(default=None, ge=1900, le=2100),
        year_to: int | None = Query(default=None, ge=1900, le=2100),
        oa_only: bool = Query(default=False),
        limit: int = Query(default=25, ge=1, le=500),
        page: int = Query(default=1, ge=1),
        page_size: int | None = Query(default=None, ge=1, le=100),
    ) -> dict[str, Any]:
        if year_from is not None and year_to is not None and year_from > year_to:
            raise HTTPException(status_code=400, detail="year_from cannot be greater than year_to")
        try:
            all_rows = get_analytics().search_local_works(
                query=q,
                institution=institution,
                topic=topic,
                year_from=year_from,
                year_to=year_to,
                open_access_only=oa_only,
                limit=500,
            )
        except FileNotFoundError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        total = len(all_rows)
        effective_size = page_size if page_size is not None else limit
        total_pages = max(1, math.ceil(total / effective_size))
        current_page = min(page, total_pages)
        start_idx = (current_page - 1) * effective_size
        page_rows = all_rows[start_idx : start_idx + effective_size]
        return {
            "works": page_rows,
            "total": total,
            "page": current_page,
            "page_size": effective_size,
            "total_pages": total_pages,
        }

    @app.get("/api/search")
    def api_search(
        q: str = Query(default=""),
        sources: str = Query(default=",".join(ALLOWED_SOURCES)),
        limit: int = Query(default=10, ge=1, le=100),
        page: int = Query(default=1, ge=1),
        page_size: int | None = Query(default=None, ge=1, le=50),
        country: str = Query(default=""),
        year_from: int | None = Query(default=None, ge=1900, le=2100),
        year_to: int | None = Query(default=None, ge=1900, le=2100),
        oa_only: bool = Query(default=False),
        offline: bool = Query(default=False),
    ) -> dict[str, Any]:
        query_clean = q.strip()
        if not query_clean:
            raise HTTPException(status_code=400, detail="Query parameter 'q' must not be empty")
        if year_from is not None and year_to is not None and year_from > year_to:
            raise HTTPException(status_code=400, detail="year_from cannot be greater than year_to")

        requested_sources = [s.strip().lower() for s in sources.split(",") if s.strip()]
        if not requested_sources:
            raise HTTPException(status_code=400, detail="At least one source must be selected")
        invalid_sources = [s for s in requested_sources if s not in ALLOWED_SOURCES]
        if invalid_sources:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown sources: {invalid_sources}. Allowed: {list(ALLOWED_SOURCES)}",
            )

        effective_size = page_size if page_size is not None else limit
        use_paging = page > 1 or page_size is not None
        if use_paging:
            needed = page * effective_size + 1
            pool_limit = min(200, ((needed + 39) // 40) * 40)
        else:
            pool_limit = limit

        resp = get_searcher().search(
            query=query_clean,
            sources=requested_sources,
            limit=pool_limit,
            country=country.strip() or None,
            year_from=year_from,
            year_to=year_to,
            open_access=oa_only,
            offline=offline,
        )
        payload = _enrich_search_payload(resp)
        all_works = payload.get("works", [])
        start_idx = (page - 1) * effective_size
        page_works = all_works[start_idx : start_idx + effective_size]
        payload["works"] = page_works
        if page > 1:
            payload["researchers"] = []
        payload["page"] = page
        payload["page_size"] = effective_size
        payload["has_more"] = (start_idx + len(page_works)) < len(all_works) or (
            len(all_works) >= pool_limit and pool_limit < 200
        )
        return payload

    @app.get("/api/odkn/catalog")
    @app.get("/api/okf/catalog")
    def api_odkn_catalog() -> dict[str, Any]:
        return _build_catalog(root)

    @app.get("/.well-known/odkn.json")
    @app.get("/.well-known/okf.json")
    def api_well_known_odkn() -> dict[str, Any]:
        return _build_well_known(root)

    return app


app = create_app()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run Ciencia Bolivia Astro + OJS dashboard server."
    )
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8080, help="Bind port (default: 8080)")
    args = parser.parse_args()
    uvicorn.run(app, host=args.host, port=args.port, log_level="info")


if __name__ == "__main__":
    main()
