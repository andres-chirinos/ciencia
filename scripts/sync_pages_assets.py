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

# Public-facing Spanish display names for bibliographic catalogs (jargon-free)
PUBLIC_SOURCE_LABELS: dict[str, str] = {
    "openalex": "OpenAlex",
    "crossref": "Crossref",
    "europepmc": "Europe PMC",
    "scielo": "SciELO Bolivia",
    "arxiv": "arXiv",
    "semantic_scholar": "Semantic Scholar",
    "orcid": "Registro de autoría",
}

# Thematic datasets exposed in `/datos` (strictly domain-only; technical
# classifications, crosswalks, and `bolivia_institution_audit` stay inside
# `knowledge/` and `data/processed/`).
THEMATIC_DATASETS: tuple[dict[str, Any], ...] = (
    {
        "slug": "bolivia-science-works",
        "file_stem": "bolivia_works",
        "title": "Publicaciones",
        "subtitle": "Base de datos completa de artículos y publicaciones científicas de Bolivia",
        "description": (
            "Publicaciones verificadas con afiliación boliviana armonizadas entre múltiples "
            "catálogos: título, autoría, institución, departamento, disciplina, modalidad de "
            "acceso abierto, año, fuentes y citaciones."
        ),
        "period": "2000–2026",
        "visible_columns": [
            {"key": "year", "label": "Año", "type": "number"},
            {"key": "title", "label": "Título", "type": "work_link"},
            {"key": "authors", "label": "Autoría", "type": "authors"},
            {"key": "primary_institution", "label": "Institución", "type": "text"},
            {"key": "department", "label": "Departamento", "type": "department"},
            {"key": "field_name", "label": "Disciplina", "type": "discipline"},
            {"key": "oa_status", "label": "Acceso", "type": "oa_status"},
            {"key": "sources_count", "label": "Fuentes", "type": "number"},
            {"key": "cited_by_count", "label": "Citaciones", "type": "number"},
        ],
        "extra_keys": (
            "oa_url",
            "url",
            "work_type",
            "primary_institution_id",
            "corroborated_sources",
            "is_scielo_bolivia",
        ),
    },
    {
        "slug": "bolivia-annual",
        "file_stem": "bolivia_annual",
        "title": "Serie",
        "subtitle": "Evolución anual de la producción científica boliviana (2010–2026)",
        "description": (
            "Totales anuales verificados de publicaciones, acceso abierto, citaciones, "
            "colaboración internacional e instituciones activas."
        ),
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
        "subtitle": "Universidades, centros y museos bolivianos en los 9 departamentos",
        "description": (
            "Directorio departamental de 47 instituciones bolivianas verificadas con volumen "
            "de obras, acceso abierto, citaciones, colaboración externa e índice estimado."
        ),
        "period": "2010–2026",
        "visible_columns": [
            {"key": "rank", "label": "Posición", "type": "number"},
            {"key": "name", "label": "Institución", "type": "text"},
            {"key": "department", "label": "Departamento", "type": "department"},
            {"key": "institution_type", "label": "Tipo", "type": "institution_type"},
            {"key": "works_count", "label": "Publicaciones", "type": "number"},
            {"key": "oa_rate", "label": "Abierto", "type": "percent"},
            {"key": "cited_by_count", "label": "Citaciones", "type": "number"},
            {"key": "h_index_est", "label": "Índice", "type": "number"},
        ],
    },
    {
        "slug": "bolivia-collaborations",
        "file_stem": "bolivia_collaborations",
        "title": "Países",
        "subtitle": "Principales países socios en coautorías científicas con Bolivia",
        "description": (
            "Distribución de los 25 principales países socios por región, obras compartidas, "
            "acceso abierto, citaciones y participación relativa."
        ),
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
        "description": (
            "Las 18 disciplinas con mayor volumen de publicaciones bolivianas, acceso abierto, "
            "impacto por citas y crecimiento reciente."
        ),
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
    {
        "slug": "bolivia-dept-disciplines",
        "file_stem": "bolivia_dept_disciplines",
        "title": "Territorio",
        "subtitle": "Especialización disciplinar de los 9 departamentos de Bolivia",
        "description": (
            "Matriz departamental por disciplina científica con volumen de publicaciones, "
            "acceso abierto, citaciones, participación departamental e índice de especialización."
        ),
        "period": "2010–2026",
        "visible_columns": [
            {"key": "department", "label": "Departamento", "type": "department"},
            {"key": "field_name", "label": "Disciplina", "type": "discipline"},
            {"key": "works_count", "label": "Publicaciones", "type": "number"},
            {"key": "oa_rate", "label": "Abierto", "type": "percent"},
            {"key": "cited_by_count", "label": "Citaciones", "type": "number"},
            {"key": "dept_share_pct", "label": "Participación", "type": "percent"},
            {"key": "rca_index", "label": "Especialización", "type": "decimal"},
        ],
    },
    {
        "slug": "bolivia-inst-disciplines",
        "file_stem": "bolivia_inst_disciplines",
        "title": "Especialidades",
        "subtitle": "Disciplinas principales por institución científica boliviana",
        "description": (
            "Cruce entre instituciones verificadas y sus áreas de mayor producción científica, "
            "acceso abierto, citaciones y peso interno."
        ),
        "period": "2010–2026",
        "visible_columns": [
            {"key": "short_name", "label": "Institución", "type": "text"},
            {"key": "department", "label": "Departamento", "type": "department"},
            {"key": "field_name", "label": "Disciplina", "type": "discipline"},
            {"key": "works_count", "label": "Publicaciones", "type": "number"},
            {"key": "oa_rate", "label": "Abierto", "type": "percent"},
            {"key": "cited_by_count", "label": "Citaciones", "type": "number"},
            {"key": "inst_share_pct", "label": "Participación", "type": "percent"},
        ],
    },
    {
        "slug": "bolivia-source-coverage",
        "file_stem": "bolivia_source_coverage",
        "title": "Fuentes",
        "subtitle": "Cobertura y coincidencia entre catálogos bibliográficos",
        "description": (
            "Comparación de volumen, registros exclusivos, confirmación en múltiples catálogos "
            "y proporción en acceso abierto por cada fuente bibliográfica."
        ),
        "period": "2000–2026",
        "visible_columns": [
            {"key": "source_code", "label": "Catálogo", "type": "source"},
            {"key": "source_role", "label": "Función", "type": "source_role"},
            {"key": "works_total", "label": "Registros", "type": "number"},
            {"key": "unique_works_count", "label": "Exclusivos", "type": "number"},
            {"key": "corroborated_works_count", "label": "Confirmados", "type": "number"},
            {"key": "corroboration_rate", "label": "Coincidencia", "type": "percent"},
            {"key": "oa_rate", "label": "Abierto", "type": "percent"},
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


def _safe_int(value: Any, default: int = 0) -> int:
    text = str(value or "").strip()
    if text.isdigit():
        return int(text)
    try:
        return int(float(text))
    except (TypeError, ValueError):
        return default


def _coerce_work_record(row: dict[str, str]) -> dict[str, Any]:
    oa_flag = str(row.get("is_open_access", "")).strip().lower() in {"true", "1", "yes"}
    scielo_flag = str(row.get("is_scielo_bolivia", "")).strip().lower() in {"true", "1", "yes"}
    corroborated = str(row.get("corroborated_sources") or row.get("sources") or "").strip()
    sources_count = _safe_int(row.get("sources_count"), default=0)
    if sources_count <= 0:
        parts = [s.strip() for s in corroborated.split(";") if s.strip()]
        sources_count = max(1, len(parts))

    return {
        "id": row.get("id", ""),
        "title": row.get("title", ""),
        "abstract": row.get("abstract", ""),
        "authors": row.get("authors", ""),
        "institutions": row.get("institutions", ""),
        "primary_institution": row.get("primary_institution", ""),
        "primary_institution_id": row.get("primary_institution_id", ""),
        "department": row.get("department", "Bolivia") or "Bolivia",
        "codigo_ine_dep": row.get("codigo_ine_dep", ""),
        "countries": row.get("countries", ""),
        "year": _safe_int(row.get("year"), default=0),
        "publication_date": row.get("publication_date", ""),
        "venue": row.get("venue", ""),
        "primary_topic": row.get("primary_topic", ""),
        "field_name": row.get("field_name", "") or row.get("primary_topic", ""),
        "is_open_access": oa_flag,
        "oa_status": row.get("oa_status", "closed") or "closed",
        "oa_url": row.get("oa_url", ""),
        "url": row.get("url", ""),
        "doi": row.get("doi", ""),
        "cited_by_count": _safe_int(row.get("cited_by_count"), default=0),
        "language": row.get("language", ""),
        "work_type": row.get("work_type", "article") or "article",
        "source": row.get("source", ""),
        "sources": row.get("sources", ""),
        "sources_count": sources_count,
        "corroborated_sources": corroborated,
        "is_scielo_bolivia": scielo_flag,
        "funder_names": row.get("funder_names", ""),
        "license": row.get("license", ""),
        "orcid_count": _safe_int(row.get("orcid_count"), default=0),
    }


def _sanitize_summary_for_public(summary_data: dict[str, Any]) -> dict[str, Any]:
    """Return a clean public copy of dashboard_summary without technical acronyms in labels."""
    clean = dict(summary_data)
    for key in ("source_coverage", "sources_coverage"):
        raw_items = clean.get(key)
        if isinstance(raw_items, list):
            sanitized: list[dict[str, Any]] = []
            for item in raw_items:
                entry = dict(item)
                code = str(entry.get("source_code", "")).strip().lower()
                if code in PUBLIC_SOURCE_LABELS:
                    entry["source_label_es"] = PUBLIC_SOURCE_LABELS[code]
                sanitized.append(entry)
            clean[key] = sanitized
    return clean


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

    # 1. Summary JSON (public-sanitized read-only copy)
    summary_src = proc_dir / "dashboard_summary.json"
    if not summary_src.is_file():
        raise FileNotFoundError(f"Missing processed summary file: {summary_src}")
    summary_data = json.loads(summary_src.read_text(encoding="utf-8"))
    public_summary = _sanitize_summary_for_public(summary_data)
    _write_json(pub_data_dir / "dashboard_summary.json", public_summary)

    # 2. Thematic datasets catalog + direct CSV downloads (8 public thematic datasets)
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
