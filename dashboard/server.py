"""FastAPI server for the Bolivia Open Science Editorial Explorer.

Serves:
- Pre-built Astro 5 static pages (`/`, `/instituciones`, `/colaboracion`, `/buscador`, `/datos`)
- Domain-only read-only JSON endpoints (`/api/health`, `/api/summary`, `/api/annual`,
  `/api/institutions`, `/api/collaborations`, `/api/topics`, `/api/datasets`, `/api/search`,
  `/api/dept-disciplines`, `/api/inst-disciplines`, `/api/inst-collaborations`,
  `/api/source-coverage`)
- Static read-only `/knowledge/` ODKN package files for machine consumers (not linked in public UI)
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

import uvicorn
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from biblio_okf.bolivia_analytics import BoliviaScienceAnalytics

ASTRO_ROUTES: tuple[str, ...] = ("", "instituciones", "colaboracion", "buscador", "datos")

THEMATIC_DATASET_META: tuple[dict[str, str], ...] = (
    {
        "slug": "bolivia-science-works",
        "file_stem": "bolivia_works",
        "title": "Publicaciones",
        "description": "Corpus verificado de publicaciones con afiliación boliviana armonizadas entre múltiples fuentes.",
    },
    {
        "slug": "bolivia-annual",
        "file_stem": "bolivia_annual",
        "title": "Serie",
        "description": "Totales anuales de publicaciones, acceso abierto, citaciones y colaboración (2010–2026).",
    },
    {
        "slug": "bolivia-institutions",
        "file_stem": "bolivia_institutions",
        "title": "Instituciones",
        "description": "Directorio departamental de 47 universidades, centros y museos bolivianos en los 9 departamentos.",
    },
    {
        "slug": "bolivia-collaborations",
        "file_stem": "bolivia_collaborations",
        "title": "Países",
        "description": "Principales 25 países socios en coautorías científicas con Bolivia.",
    },
    {
        "slug": "bolivia-topics",
        "file_stem": "bolivia_topics",
        "title": "Disciplinas",
        "description": "Las 18 áreas temáticas con mayor volumen de producción boliviana.",
    },
    {
        "slug": "bolivia-dept-disciplines",
        "file_stem": "bolivia_dept_disciplines",
        "title": "Territorio",
        "description": "Matriz departamental de especialización disciplinar para los 9 departamentos de Bolivia.",
    },
    {
        "slug": "bolivia-inst-disciplines",
        "file_stem": "bolivia_inst_disciplines",
        "title": "Especialidades",
        "description": "Distribución temática por institución científica boliviana verificada.",
    },
    {
        "slug": "bolivia-source-coverage",
        "file_stem": "bolivia_source_coverage",
        "title": "Fuentes",
        "description": "Cobertura, exclusividad y coincidencia entre catálogos bibliográficos.",
    },
)


def _resolve_datasets_dir(repo_root: Path, data_dir: Path | None) -> Path:
    if data_dir is not None:
        return Path(data_dir).resolve()
    processed_ds = repo_root / "data" / "processed" / "datasets"
    if processed_ds.is_dir():
        return processed_ds
    return repo_root / "data"


def _read_csv_records(csv_path: Path) -> list[dict[str, str]]:
    if not csv_path.is_file():
        return []
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def _load_thematic_datasets(datasets_dir: Path) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for meta in THEMATIC_DATASET_META:
        csv_path = datasets_dir / f"{meta['file_stem']}.csv"
        if not csv_path.is_file():
            continue
        with csv_path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            cols = list(reader.fieldnames or [])
            rows = list(reader)
        items.append({
            "slug": meta["slug"],
            "title": meta["title"],
            "description": meta["description"],
            "rows_count": len(rows),
            "columns_count": len(cols),
            "download_csv": f"/data/downloads/{meta['file_stem']}.csv",
            "size_bytes": csv_path.stat().st_size,
        })
    return items


def create_app(
    *,
    repo_root: Path | None = None,
    data_dir: Path | None = None,
    dist_dir: Path | None = None,
    analytics: BoliviaScienceAnalytics | None = None,
) -> FastAPI:
    """Create FastAPI app serving the editorial Astro explorer, domain APIs, and `/knowledge/`."""
    root = Path(repo_root).resolve() if repo_root else REPO_ROOT
    resolved_data_dir = _resolve_datasets_dir(root, data_dir)
    resolved_dist = Path(dist_dir).resolve() if dist_dir else (root / "dashboard" / "dist")
    knowledge_dir = root / "knowledge"

    app = FastAPI(title="Ciencia Bolivia Explorer", version="0.4.0")
    analytics_engine = analytics or BoliviaScienceAnalytics(data_dir=resolved_data_dir)
    app.state.analytics = analytics_engine
    app.state.repo_root = root
    app.state.dist_dir = resolved_dist

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "astro_built": (resolved_dist / "index.html").is_file(),
            "knowledge_available": (knowledge_dir / "index.md").is_file(),
            "datasets_count": len(_load_thematic_datasets(resolved_data_dir)),
        }

    @app.get("/api/summary")
    def summary() -> dict[str, Any]:
        return analytics_engine.get_summary()

    @app.get("/api/annual")
    def annual(
        year_from: int | None = Query(default=None, ge=1900, le=2100),
        year_to: int | None = Query(default=None, ge=1900, le=2100),
    ) -> dict[str, Any]:
        rows = analytics_engine.get_annual_trends(year_from=year_from, year_to=year_to)
        return {"count": len(rows), "items": rows}

    @app.get("/api/institutions")
    def institutions(
        limit: int = Query(default=50, ge=1, le=200),
        sort_by: str = Query(default="works_count"),
        department: str | None = Query(default=None),
    ) -> dict[str, Any]:
        rows = analytics_engine.get_institutions(limit=limit, sort_by=sort_by)
        if department:
            rows = [r for r in rows if str(r.get("department", "")).lower() == department.lower()]
        return {"count": len(rows), "items": rows}

    @app.get("/api/collaborations")
    def collaborations(limit: int = Query(default=25, ge=1, le=200)) -> dict[str, Any]:
        rows = analytics_engine.get_collaborations(limit=limit)
        return {"count": len(rows), "items": rows}

    @app.get("/api/topics")
    def topics(limit: int = Query(default=20, ge=1, le=200)) -> dict[str, Any]:
        rows = analytics_engine.get_topics(limit=limit)
        return {"count": len(rows), "items": rows}

    @app.get("/api/dept-disciplines")
    def dept_disciplines(
        department: str | None = Query(default=None),
        field_name: str | None = Query(default=None),
        limit: int = Query(default=200, ge=1, le=500),
    ) -> dict[str, Any]:
        rows = _read_csv_records(resolved_data_dir / "bolivia_dept_disciplines.csv")
        if department:
            rows = [r for r in rows if str(r.get("department", "")).lower() == department.lower()]
        if field_name:
            rows = [r for r in rows if str(r.get("field_name", "")).lower() == field_name.lower()]
        rows = rows[:limit]
        return {"count": len(rows), "items": rows}

    @app.get("/api/inst-disciplines")
    def inst_disciplines(
        institution_id: str | None = Query(default=None),
        department: str | None = Query(default=None),
        limit: int = Query(default=350, ge=1, le=1000),
    ) -> dict[str, Any]:
        rows = _read_csv_records(resolved_data_dir / "bolivia_inst_disciplines.csv")
        if institution_id:
            rows = [
                r
                for r in rows
                if str(r.get("institution_id", "")).lower() == institution_id.lower()
            ]
        if department:
            rows = [r for r in rows if str(r.get("department", "")).lower() == department.lower()]
        rows = rows[:limit]
        return {"count": len(rows), "items": rows}

    @app.get("/api/inst-collaborations")
    def inst_collaborations(
        institution_id: str | None = Query(default=None),
        country_code: str | None = Query(default=None),
        region: str | None = Query(default=None),
        limit: int = Query(default=600, ge=1, le=1000),
    ) -> dict[str, Any]:
        rows = _read_csv_records(resolved_data_dir / "bolivia_inst_collaborations.csv")
        if institution_id:
            rows = [
                r
                for r in rows
                if str(r.get("institution_id", "")).lower() == institution_id.lower()
            ]
        if country_code:
            rows = [
                r
                for r in rows
                if str(r.get("country_code", "")).lower() == country_code.lower()
            ]
        if region:
            rows = [r for r in rows if str(r.get("region", "")).lower() == region.lower()]
        rows = rows[:limit]
        return {"count": len(rows), "items": rows}

    @app.get("/api/source-coverage")
    def source_coverage() -> dict[str, Any]:
        rows = _read_csv_records(resolved_data_dir / "bolivia_source_coverage.csv")
        return {"count": len(rows), "items": rows}

    @app.get("/api/datasets")
    def datasets() -> dict[str, Any]:
        items = _load_thematic_datasets(resolved_data_dir)
        return {"count": len(items), "datasets": items}

    @app.get("/api/search")
    def search(
        q: str = Query(default=""),
        topic: str | None = Query(default=None),
        oa_status: str | None = Query(default=None),
        department: str | None = Query(default=None),
        institution_id: str | None = Query(default=None),
        source: str | None = Query(default=None),
        year_from: int | None = Query(default=None, ge=1900, le=2100),
        year_to: int | None = Query(default=None, ge=1900, le=2100),
        limit: int = Query(default=40, ge=1, le=500),
    ) -> dict[str, Any]:
        works_csv = resolved_data_dir / "bolivia_works.csv"
        if not works_csv.is_file():
            return {"count": 0, "works": []}
        needle = q.strip().lower()
        source_needle = source.strip().lower() if source else ""
        results: list[dict[str, Any]] = []
        with works_csv.open("r", encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                raw_year = str(row.get("year", "")).strip()
                row_year = int(raw_year) if raw_year.isdigit() else 0
                if year_from is not None and row_year < year_from:
                    continue
                if year_to is not None and row_year > year_to:
                    continue
                if topic:
                    row_topic = str(row.get("primary_topic", "")).lower()
                    row_field = str(row.get("field_name", "")).lower()
                    if topic.lower() not in {row_topic, row_field}:
                        continue
                if oa_status and str(row.get("oa_status", "")).lower() != oa_status.lower():
                    continue
                if department and str(row.get("department", "")).lower() != department.lower():
                    continue
                if (
                    institution_id
                    and str(row.get("primary_institution_id", "")).lower()
                    != institution_id.lower()
                ):
                    continue
                if source_needle:
                    corrob = {
                        part.strip().lower()
                        for part in str(
                            row.get("corroborated_sources") or row.get("sources") or ""
                        ).split(";")
                        if part.strip()
                    }
                    if source_needle == "multi":
                        if len(corrob) < 2:
                            continue
                    elif source_needle not in corrob and str(row.get("source", "")).lower() != source_needle:
                        continue
                if needle:
                    hay = " ".join(
                        str(row.get(k, ""))
                        for k in (
                            "title",
                            "authors",
                            "primary_institution",
                            "department",
                            "field_name",
                            "primary_topic",
                            "venue",
                        )
                    ).lower()
                    if needle not in hay:
                        continue
                results.append(row)
                if len(results) >= limit:
                    break
        return {"count": len(results), "works": results}

    # Serve static read-only ODKN bundle at `/knowledge/` for machine consumers
    if knowledge_dir.is_dir():
        app.mount(
            "/knowledge",
            StaticFiles(directory=str(knowledge_dir), html=False),
            name="knowledge-bundle",
        )

    def _serve_astro_page(route: str) -> FileResponse:
        target = resolved_dist / "index.html" if not route else resolved_dist / route / "index.html"
        if not target.is_file():
            raise HTTPException(
                status_code=404,
                detail="Explorador Astro no compilado. Ejecuta `npm run build` en dashboard/.",
            )
        return FileResponse(target, media_type="text/html; charset=utf-8")

    for route in ASTRO_ROUTES:
        path_url = "/" if not route else f"/{route}"
        app.add_api_route(path_url, lambda r=route: _serve_astro_page(r), methods=["GET"])
        if route:
            app.add_api_route(
                f"/{route}/", lambda r=route: _serve_astro_page(r), methods=["GET"]
            )

    if resolved_dist.is_dir():
        for subdir in ("_astro", "data"):
            sub_path = resolved_dist / subdir
            if sub_path.is_dir():
                app.mount(f"/{subdir}", StaticFiles(directory=str(sub_path)), name=f"dist-{subdir}")

    return app


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run local preview server for Ciencia Bolivia.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args(argv)

    app = create_app()
    print(json.dumps({"url": f"http://{args.host}:{args.port}/", "status": "starting"}))
    uvicorn.run(app, host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
