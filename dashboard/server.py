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


def _utc_now_iso() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_markdown_frontmatter(path: Path) -> dict[str, Any]:
    """Parse YAML frontmatter from an OKF markdown file."""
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


def _collect_okf_nodes(directory: Path) -> list[dict[str, Any]]:
    """Collect structured OKF node summaries from markdown files in a directory."""
    if not directory.is_dir():
        return []
    nodes: list[dict[str, Any]] = []
    for md_path in sorted(directory.glob("*.md")):
        if md_path.name in {"index.md", "log.md", "README.md"}:
            continue
        meta = _parse_markdown_frontmatter(md_path)
        contracts = meta.get("contracts") or []
        contract_types: list[str] = []
        if isinstance(contracts, list):
            for c in contracts:
                if isinstance(c, dict) and c.get("type"):
                    contract_types.append(str(c["type"]))
        nodes.append(
            {
                "slug": md_path.stem,
                "path": f"{directory.name}/{md_path.name}",
                "type": meta.get("type", "Concept"),
                "title": meta.get("title", md_path.stem),
                "description": meta.get("description", ""),
                "license": meta.get("license", ""),
                "skos": meta.get("skos", ""),
                "contracts": contract_types,
            }
        )
    return nodes


def _enrich_search_payload(response_obj: Any) -> dict[str, Any]:
    """Convert SearchResponse (or dict) into JSON payload with BibTeX and OKF Markdown."""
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
                    enriched["okf_markdown"] = work_obj.to_okf_markdown()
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
        title="Ciencia Bolivia — Observatorio de Ciencia Abierta (Biblio-OKF)",
        version="0.2.0",
        description="REST API y explorador Astro + OJS sobre producción científica de Bolivia y búsqueda bibliográfica federada.",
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
            raise HTTPException(status_code=404, detail="viz.html not found; run okf visualize first.")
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

    @app.get("/api/okf/catalog")
    def api_okf_catalog() -> dict[str, Any]:
        llms_path = root / "llms.txt"
        mcp_path = root / "mcp_config.example.json"
        viz_path = root / "viz.html"

        llms_txt = llms_path.read_text(encoding="utf-8") if llms_path.is_file() else ""
        mcp_config: dict[str, Any] | None = None
        if mcp_path.is_file():
            try:
                mcp_config = json.loads(mcp_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                mcp_config = None

        return {
            "viz_available": viz_path.is_file(),
            "llms_txt": llms_txt,
            "mcp_config": mcp_config,
            "connectors": _collect_okf_nodes(root / "connectors"),
            "datasets": _collect_okf_nodes(root / "datasets"),
        }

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
