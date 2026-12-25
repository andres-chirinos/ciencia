"""Read-only data synchronization from `data/processed/` to `dashboard/public/data/`.

Produces strictly domain-focused, jargon-free JSON and CSV downloads for the
offline-first editorial web explorer (`dashboard/`). Never mutates `knowledge/`
or `data/processed/`.
"""

from __future__ import annotations

import argparse
import csv
import json
import shutil
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PROCESSED_DIR = REPO_ROOT / "data" / "processed"
DEFAULT_PUBLIC_DIR = REPO_ROOT / "dashboard" / "public"

# Thematic datasets exposed in `/datos` (strictly domain-only; technical
# classifications/crosswalks stay inside `knowledge/` and `data/processed/`).
THEMATIC_DATASETS: tuple[dict[str, Any], ...] = (
    {
        "slug": "bolivia-science-works",
        "file_stem": "bolivia_works",
        "title": "Publicaciones",
        "subtitle": "Base de datos completa de artículos y publicaciones científicas de Bolivia",
        "description": "Todos los artículos verificados con afiliación boliviana: título, autoría, institución, disciplina, modalidad de acceso abierto, año y citaciones.",
        "period": "2000–2026",
        "visible_columns": [
            {"key": "year", "label": "Año", "type": "number"},
            {"key": "title", "label": "Título", "type": "work_link"},
            {"key": "authors", "label": "Autoría", "type": "authors"},
            {"key": "primary_institution", "label": "Institución", "type": "text"},
            {"key": "primary_topic", "label": "Disciplina", "type": "discipline"},
            {"key": "oa_status", "label": "Acceso", "type": "oa_status"},
            {"key": "cited_by_count", "label": "Citaciones", "type": "number"},
        ],
        "extra_keys": ("oa_url", "url", "work_type"),
    },
    {
        "slug": "bolivia-annual",
        "file_stem": "bolivia_annual",
        "title": "Serie",
        "subtitle": "Evolución anual de la producción científica boliviana (2010–2026)",
        "description": "Totales anuales de publicaciones, acceso abierto, citaciones, colaboración internacional e instituciones activas.",
        "period": "2010–2026",
        "visible_columns": [
            {"key": "year", "label": "Año", "type": "number"},
            {"key": "works_count", "label": "Publicaciones", "type": "number"},
            {"key": "oa_works_count", "label": "Abierto", "type": "number"},
            {"key": "oa_rate", "label": "Proporción", "type": "percent"},
            {"key": "cited_by_count", "label": "Citaciones", "type": "number"},
            {"key": "intl_collab_rate", "label": "Colaboración", "type": "percent"},
            {"key": "active_institutions", "label": "Instituciones", "type": "number"},
        ],
    },
    {
        "slug": "bolivia-institutions",
        "file_stem": "bolivia_institutions",
        "title": "Instituciones",
        "subtitle": "Universidades, centros y repositorios bolivianos con producción académica",
        "description": "Directorio departamental de 24 instituciones bolivianas verificadas con volumen de obras, acceso abierto, citas e índice estimado.",
        "period": "2010–2026",
        "visible_columns": [
            {"key": "rank", "label": "Posición", "type": "number"},
            {"key": "name", "label": "Institución", "type": "text"},
            {"key": "department", "label": "Departamento", "type": "text"},
            {"key": "works_count", "label": "Publicaciones", "type": "number"},
            {"key": "oa_rate", "label": "Abierto", "type": "percent"},
            {"key": "cited_by_count", "label": "Citaciones", "type": "number"},
            {"key": "h_index_est", "label": "Índice", "type": "number"},
        ],
    },
    {
        "slug": "bolivia-collaborations",
        "file_stem": "bolivia_collaborations",
        "title": "Colaboración",
        "subtitle": "Principales países socios en coautorías científicas con Bolivia",
        "description": "Distribución de los 20 principales países socios por región, obras compartidas, citas y disciplina destacada.",
        "period": "2010–2026",
        "visible_columns": [
            {"key": "country_name", "label": "País", "type": "country"},
            {"key": "region", "label": "Región", "type": "text"},
            {"key": "shared_works_count", "label": "Compartidas", "type": "number"},
            {"key": "oa_rate", "label": "Abierto", "type": "percent"},
            {"key": "cited_by_count", "label": "Citaciones", "type": "number"},
            {"key": "share_of_intl_pct", "label": "Participación", "type": "percent"},
        ],
    },
    {
        "slug": "bolivia-topics",
        "file_stem": "bolivia_topics",
        "title": "Disciplinas",
        "subtitle": "Áreas temáticas principales de la ciencia en Bolivia",
        "description": "Las 15 disciplinas con mayor volumen de publicaciones bolivianas, impacto por citas y crecimiento reciente.",
        "period": "2010–2026",
        "visible_columns": [
            {"key": "field_name", "label": "Disciplina", "type": "discipline"},
            {"key": "works_count", "label": "Publicaciones", "type": "number"},
            {"key": "oa_rate", "label": "Abierto", "type": "percent"},
            {"key": "cited_by_count", "label": "Citaciones", "type": "number"},
            {"key": "share_pct", "label": "Participación", "type": "percent"},
            {"key": "growth_2015_2025_pct", "label": "Crecimiento", "type": "percent"},
        ],
    },
)


def _read_csv_rows(csv_path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = list(reader.fieldnames or [])
        rows = [dict(row) for row in reader]
    return fieldnames, rows


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    path.write_bytes(text.encode("utf-8"))


def _coerce_work_record(row: dict[str, str]) -> dict[str, Any]:
    year_val = int(row["year"]) if str(row.get("year", "")).strip().isdigit() else 0
    cites_val = (
        int(row["cited_by_count"])
        if str(row.get("cited_by_count", "")).strip().isdigit()
        else 0
    )
    oa_flag = str(row.get("is_open_access", "")).strip().lower() in {"true", "1", "yes"}
    return {
        "title": row.get("title", ""),
        "abstract": row.get("abstract", ""),
        "authors": row.get("authors", ""),
        "institutions": row.get("institutions", ""),
        "primary_institution": row.get("primary_institution", ""),
        "year": year_val,
        "publication_date": row.get("publication_date", ""),
        "venue": row.get("venue", ""),
        "primary_topic": row.get("primary_topic", ""),
        "is_open_access": oa_flag,
        "oa_status": row.get("oa_status", "closed"),
        "oa_url": row.get("oa_url", ""),
        "url": row.get("url", ""),
        "doi": row.get("doi", ""),
        "cited_by_count": cites_val,
        "language": row.get("language", ""),
        "work_type": row.get("work_type", "article"),
    }


def sync_pages_assets(
    repo_root: Path | None = None,
    public_dir: Path | None = None,
    processed_dir: Path | None = None,
) -> dict[str, Any]:
    """Copy read-only domain data from `data/processed/` into `dashboard/public/data/`."""
    root = Path(repo_root).resolve() if repo_root else REPO_ROOT
    proc_dir = Path(processed_dir).resolve() if processed_dir else (root / "data" / "processed")
    datasets_dir = proc_dir / "datasets"
    pub_dir = Path(public_dir).resolve() if public_dir else (root / "dashboard" / "public")
    pub_data_dir = pub_dir / "data"
    downloads_dir = pub_data_dir / "downloads"

    pub_dir.mkdir(parents=True, exist_ok=True)
    pub_data_dir.mkdir(parents=True, exist_ok=True)
    downloads_dir.mkdir(parents=True, exist_ok=True)

    # Ensure GitHub Pages does not run Jekyll
    (pub_dir / ".nojekyll").write_text("", encoding="utf-8")

    # 1. Summary JSON
    summary_src = proc_dir / "dashboard_summary.json"
    if not summary_src.is_file():
        raise FileNotFoundError(f"Missing processed summary file: {summary_src}")
    summary_data = json.loads(summary_src.read_text(encoding="utf-8"))
    _write_json(pub_data_dir / "dashboard_summary.json", summary_data)

    # 2. Thematic datasets catalog + direct CSV downloads
    catalog_entries: list[dict[str, Any]] = []
    works_records: list[dict[str, Any]] = []

    for spec in THEMATIC_DATASETS:
        stem = spec["file_stem"]
        csv_src = datasets_dir / f"{stem}.csv"
        if not csv_src.is_file():
            raise FileNotFoundError(f"Missing processed dataset CSV: {csv_src}")

        csv_dst = downloads_dir / f"{stem}.csv"
        shutil.copy2(csv_src, csv_dst)

        fieldnames, rows = _read_csv_rows(csv_src)
        if stem == "bolivia_works":
            works_records = [_coerce_work_record(r) for r in rows]

        visible_keys = [col["key"] for col in spec["visible_columns"]]
        extra_keys = list(spec.get("extra_keys", ()))
        export_keys = [*visible_keys, *(k for k in extra_keys if k not in visible_keys)]
        preview_rows = [{k: row.get(k, "") for k in export_keys} for row in rows]

        catalog_entries.append({
            "slug": spec["slug"],
            "title": spec["title"],
            "subtitle": spec["subtitle"],
            "description": spec["description"],
            "period": spec["period"],
            "rows_count": len(rows),
            "columns_count": len(fieldnames),
            "download_csv": f"data/downloads/{stem}.csv",
            "size_bytes": csv_src.stat().st_size,
            "visible_columns": spec["visible_columns"],
            "rows": preview_rows,
        })

    _write_json(
        pub_data_dir / "datasets_catalog.json",
        {
            "generated_at": summary_data.get("provenance", {}).get("generated_at", ""),
            "datasets": catalog_entries,
        },
    )
    _write_json(
        pub_data_dir / "bolivia_works.json",
        {
            "count": len(works_records),
            "works": works_records,
        },
    )

    return {
        "public_dir": str(pub_dir),
        "datasets_count": len(catalog_entries),
        "works_count": len(works_records),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Sync read-only domain data from data/processed/ into dashboard/public/data/."
    )
    parser.add_argument("--repo-root", type=Path, default=REPO_ROOT)
    parser.add_argument("--public-dir", type=Path, default=None)
    parser.add_argument("--processed-dir", type=Path, default=None)
    args = parser.parse_args(argv)

    result = sync_pages_assets(
        repo_root=args.repo_root,
        public_dir=args.public_dir,
        processed_dir=args.processed_dir,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
