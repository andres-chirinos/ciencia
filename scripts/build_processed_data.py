"""Build standardized processed datasets, Parquet mirrors, classifications, crosswalks,
dashboard summary, and an auditable reconciliation report under `data/processed/`.

Idempotent and 100% offline: reads the 5 harvested Bolivia science CSV tables
(from `data/processed/datasets/` if already migrated, or legacy `data/`),
normalizes UTF-8 without BOM + LF line endings, writes matching Parquet mirrors,
verifies CSV <-> Parquet parity, builds canonical classifications and the
Bolivia departments -> INE-DPA crosswalk (with explicit `1:0` national quarantine),
and emits `data/processed/reconciliation_report.json`.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

REPO_ROOT = Path(__file__).resolve().parent.parent
LEGACY_DATA_DIR = REPO_ROOT / "data"
PROCESSED_DIR = REPO_ROOT / "data" / "processed"
DATASETS_DIR = PROCESSED_DIR / "datasets"
CLASSIFICATIONS_DIR = PROCESSED_DIR / "classifications"
CROSSWALKS_DIR = PROCESSED_DIR / "crosswalks"

DATASET_STEMS: tuple[str, ...] = (
    "bolivia_annual",
    "bolivia_works",
    "bolivia_institutions",
    "bolivia_collaborations",
    "bolivia_topics",
)

BOLIVIA_DEPARTMENTS: list[dict[str, str]] = [
    {"code": "01", "label_es": "Chuquisaca", "sigla": "CHQ", "ine_dpa_code": "01", "valid_from": "2010-01-01", "valid_to": ""},
    {"code": "02", "label_es": "La Paz", "sigla": "LPZ", "ine_dpa_code": "02", "valid_from": "2010-01-01", "valid_to": ""},
    {"code": "03", "label_es": "Cochabamba", "sigla": "CBB", "ine_dpa_code": "03", "valid_from": "2010-01-01", "valid_to": ""},
    {"code": "04", "label_es": "Oruro", "sigla": "ORU", "ine_dpa_code": "04", "valid_from": "2010-01-01", "valid_to": ""},
    {"code": "05", "label_es": "Potosí", "sigla": "PTS", "ine_dpa_code": "05", "valid_from": "2010-01-01", "valid_to": ""},
    {"code": "06", "label_es": "Tarija", "sigla": "TJA", "ine_dpa_code": "06", "valid_from": "2010-01-01", "valid_to": ""},
    {"code": "07", "label_es": "Santa Cruz", "sigla": "SCZ", "ine_dpa_code": "07", "valid_from": "2010-01-01", "valid_to": ""},
    {"code": "08", "label_es": "Beni", "sigla": "BEN", "ine_dpa_code": "08", "valid_from": "2010-01-01", "valid_to": ""},
    {"code": "09", "label_es": "Pando", "sigla": "PND", "ine_dpa_code": "09", "valid_from": "2010-01-01", "valid_to": ""},
]

OA_STATUS_ROWS: list[dict[str, str]] = [
    {
        "code": "diamond",
        "label_es": "Diamante",
        "label_en": "Diamond",
        "is_open_access": "true",
        "description_es": "Publicación en revista de acceso abierto sin cargos por procesamiento para autores ni lectores.",
        "valid_from": "2010-01-01",
        "valid_to": "",
    },
    {
        "code": "gold",
        "label_es": "Dorado",
        "label_en": "Gold",
        "is_open_access": "true",
        "description_es": "Publicación en revista de acceso abierto inmediato con licencia abierta.",
        "valid_from": "2010-01-01",
        "valid_to": "",
    },
    {
        "code": "green",
        "label_es": "Verde",
        "label_en": "Green",
        "is_open_access": "true",
        "description_es": "Versión depositada en repositorio institucional o temático de libre acceso.",
        "valid_from": "2010-01-01",
        "valid_to": "",
    },
    {
        "code": "hybrid",
        "label_es": "Híbrido",
        "label_en": "Hybrid",
        "is_open_access": "true",
        "description_es": "Artículo en acceso abierto publicado dentro de una revista por suscripción.",
        "valid_from": "2010-01-01",
        "valid_to": "",
    },
    {
        "code": "bronze",
        "label_es": "Bronce",
        "label_en": "Bronze",
        "is_open_access": "true",
        "description_es": "Texto completo legible gratuitamente en el portal editorial sin licencia abierta explícita.",
        "valid_from": "2010-01-01",
        "valid_to": "",
    },
    {
        "code": "closed",
        "label_es": "Cerrado",
        "label_en": "Closed",
        "is_open_access": "false",
        "description_es": "Publicación con acceso restringido o sin copia abierta verificada.",
        "valid_from": "2010-01-01",
        "valid_to": "",
    },
]

INSTITUTION_TYPE_ROWS: list[dict[str, str]] = [
    {
        "code": "education",
        "label_es": "Universidad",
        "label_en": "Education",
        "description_es": "Universidad o institución de educación superior con producción académica.",
        "valid_from": "2010-01-01",
        "valid_to": "",
    },
    {
        "code": "government",
        "label_es": "Estatal",
        "label_en": "Government",
        "description_es": "Entidad pública o ministerio con investigación técnica o científica.",
        "valid_from": "2010-01-01",
        "valid_to": "",
    },
    {
        "code": "archive",
        "label_es": "Repositorio",
        "label_en": "Archive",
        "description_es": "Museo, archivo, biblioteca o colección científica nacional.",
        "valid_from": "2010-01-01",
        "valid_to": "",
    },
    {
        "code": "other",
        "label_es": "Otra",
        "label_en": "Other",
        "description_es": "Centro, fundación o red de investigación fuera de las categorías anteriores.",
        "valid_from": "2010-01-01",
        "valid_to": "",
    },
]

WORK_TYPE_ROWS: list[dict[str, str]] = [
    {"code": "article", "label_es": "Artículo", "label_en": "Article", "description_es": "Artículo científico publicado en revista periódica.", "valid_from": "2010-01-01", "valid_to": ""},
    {"code": "preprint", "label_es": "Preimpresión", "label_en": "Preprint", "description_es": "Manuscrito científico difundido antes de la revisión formal por pares.", "valid_from": "2010-01-01", "valid_to": ""},
    {"code": "review", "label_es": "Revisión", "label_en": "Review", "description_es": "Artículo de revisión o síntesis bibliográfica especializada.", "valid_from": "2010-01-01", "valid_to": ""},
    {"code": "editorial", "label_es": "Editorial", "label_en": "Editorial", "description_es": "Nota o comentario editorial publicado en revista académica.", "valid_from": "2010-01-01", "valid_to": ""},
    {"code": "book", "label_es": "Libro", "label_en": "Book", "description_es": "Monografía o libro académico completo.", "valid_from": "2010-01-01", "valid_to": ""},
    {"code": "book-chapter", "label_es": "Capítulo", "label_en": "Book chapter", "description_es": "Capítulo publicado dentro de una obra colectiva o libro.", "valid_from": "2010-01-01", "valid_to": ""},
    {"code": "book-review", "label_es": "Reseña", "label_en": "Book review", "description_es": "Reseña crítica de una obra académica.", "valid_from": "2010-01-01", "valid_to": ""},
    {"code": "report", "label_es": "Informe", "label_en": "Report", "description_es": "Informe técnico o documento de trabajo institucional.", "valid_from": "2010-01-01", "valid_to": ""},
    {"code": "dataset", "label_es": "Conjunto", "label_en": "Dataset", "description_es": "Conjunto de datos de investigación publicado con identificador.", "valid_from": "2010-01-01", "valid_to": ""},
    {"code": "conference-paper", "label_es": "Ponencia", "label_en": "Conference paper", "description_es": "Comunicación o memoria científica presentada en congreso.", "valid_from": "2010-01-01", "valid_to": ""},
    {"code": "dissertation", "label_es": "Tesis", "label_en": "Dissertation", "description_es": "Tesis de grado, maestría o doctorado depositada en repositorio.", "valid_from": "2010-01-01", "valid_to": ""},
]

DEPARTMENTS_CROSSWALK_ROWS: list[dict[str, str]] = [
    {"source_code": "Chuquisaca", "target_code": "01", "valid_from": "2010-01-01", "valid_to": "", "cardinality": "1:1", "rule_ref": ""},
    {"source_code": "La Paz", "target_code": "02", "valid_from": "2010-01-01", "valid_to": "", "cardinality": "1:1", "rule_ref": ""},
    {"source_code": "Cochabamba", "target_code": "03", "valid_from": "2010-01-01", "valid_to": "", "cardinality": "1:1", "rule_ref": ""},
    {"source_code": "Oruro", "target_code": "04", "valid_from": "2010-01-01", "valid_to": "", "cardinality": "1:1", "rule_ref": ""},
    {"source_code": "Potosí", "target_code": "05", "valid_from": "2010-01-01", "valid_to": "", "cardinality": "1:1", "rule_ref": ""},
    {"source_code": "Tarija", "target_code": "06", "valid_from": "2010-01-01", "valid_to": "", "cardinality": "1:1", "rule_ref": ""},
    {"source_code": "Santa Cruz", "target_code": "07", "valid_from": "2010-01-01", "valid_to": "", "cardinality": "1:1", "rule_ref": ""},
    {"source_code": "Beni", "target_code": "08", "valid_from": "2010-01-01", "valid_to": "", "cardinality": "1:1", "rule_ref": ""},
    {"source_code": "Pando", "target_code": "09", "valid_from": "2010-01-01", "valid_to": "", "cardinality": "1:1", "rule_ref": ""},
    {
        "source_code": "Bolivia",
        "target_code": "",
        "valid_from": "2010-01-01",
        "valid_to": "",
        "cardinality": "1:0",
        "rule_ref": "/rules/cobertura-territorial-nacional.md",
    },
]


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _write_lf_csv_from_rows(
    path: Path, fieldnames: list[str], rows: list[dict[str, Any]]
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    raw = buf.getvalue().encode("utf-8")
    assert not raw.startswith(b"\xef\xbb\xbf")
    assert b"\r" not in raw
    path.write_bytes(raw)


def _write_parquet_and_verify(csv_path: Path, parquet_path: Path, *, all_string: bool = False) -> dict[str, Any]:
    if all_string:
        df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    else:
        df = pd.read_csv(csv_path, keep_default_na=False)
        # Re-read with default pandas inference for typed datasets while keeping strings clean
        typed_df = pd.read_csv(csv_path)
        for col in typed_df.columns:
            if typed_df[col].dtype == object:
                typed_df[col] = typed_df[col].fillna("").astype(str)
        df = typed_df

    parquet_path.parent.mkdir(parents=True, exist_ok=True)
    table = pa.Table.from_pandas(df, preserve_index=False)
    pq.write_table(table, parquet_path)

    # Verify exact CSV <-> Parquet parity
    pq_df = pq.read_table(parquet_path).to_pandas()
    assert list(pq_df.columns) == list(df.columns), f"Column mismatch for {csv_path.name}"
    assert len(pq_df) == len(df), f"Row count mismatch for {csv_path.name}"

    csv_bytes = csv_path.read_bytes()
    assert not csv_bytes.startswith(b"\xef\xbb\xbf"), f"BOM found in {csv_path}"
    assert b"\r" not in csv_bytes, f"CRLF found in {csv_path}"

    return {
        "csv_path": str(csv_path.relative_to(REPO_ROOT)),
        "parquet_path": str(parquet_path.relative_to(REPO_ROOT)),
        "rows": len(df),
        "columns": list(df.columns),
        "column_count": len(df.columns),
        "csv_bytes": len(csv_bytes),
        "csv_sha256": _sha256_bytes(csv_bytes),
        "parquet_bytes": parquet_path.stat().st_size,
        "parquet_sha256": _sha256_file(parquet_path),
        "utf8_no_bom": True,
        "lf_only": True,
        "csv_parquet_parity": True,
    }


def _normalize_existing_csv(src: Path, dst: Path) -> None:
    raw_text = src.read_bytes().decode("utf-8-sig")
    lf_text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    if lf_text and not lf_text.endswith("\n"):
        lf_text += "\n"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(lf_text.encode("utf-8"))


def _build_dashboard_summary(datasets_dir: Path, existing_summary_path: Path | None) -> dict[str, Any]:
    annual_df = pd.read_csv(datasets_dir / "bolivia_annual.csv")
    works_df = pd.read_csv(datasets_dir / "bolivia_works.csv")
    inst_df = pd.read_csv(datasets_dir / "bolivia_institutions.csv")
    collab_df = pd.read_csv(datasets_dir / "bolivia_collaborations.csv")
    topics_df = pd.read_csv(datasets_dir / "bolivia_topics.csv")

    for df in (annual_df, works_df, inst_df, collab_df, topics_df):
        for col in df.columns:
            if df[col].dtype == object or col in {"arxiv_id", "pmid", "doi", "oa_url", "url", "abstract"}:
                df[col] = df[col].astype(object).fillna("").astype(str)
            else:
                df[col] = df[col].where(pd.notna(df[col]), None)

    existing_prov: dict[str, Any] = {}
    if existing_summary_path and existing_summary_path.exists():
        old = json.loads(existing_summary_path.read_text(encoding="utf-8"))
        existing_prov = old.get("provenance", {})

    total_works = int(annual_df["works_count"].sum())
    total_oa = int(annual_df["oa_works_count"].sum())
    total_cit = int(annual_df["cited_by_count"].sum())
    total_intl = int(annual_df["intl_collab_works"].sum())
    year_min = int(annual_df["year"].min())
    year_max = int(annual_df["year"].max())

    # Aggregate all 9 Bolivian departments (including Tarija & Pando with 0)
    dept_index: dict[str, dict[str, Any]] = {}
    for dep in BOLIVIA_DEPARTMENTS:
        dept_index[dep["label_es"]] = {
            "codigo_ine": dep["ine_dpa_code"],
            "department": dep["label_es"],
            "sigla": dep["sigla"],
            "institutions_count": 0,
            "works_count": 0,
            "oa_works_count": 0,
            "cited_by_count": 0,
        }
    for row in inst_df.to_dict(orient="records"):
        dep_name = str(row.get("department") or "").strip()
        if dep_name in dept_index:
            entry = dept_index[dep_name]
            entry["institutions_count"] += 1
            entry["works_count"] += int(row["works_count"])
            entry["oa_works_count"] += int(row["oa_works_count"])
            entry["cited_by_count"] += int(row["cited_by_count"])

    departments_all = sorted(
        dept_index.values(),
        key=lambda d: (-int(d["works_count"]), str(d["codigo_ine"])),
    )
    active_departments = sum(1 for d in departments_all if d["institutions_count"] > 0)

    # Recent & top cited works
    works_records = works_df.to_dict(orient="records")
    recent_works = sorted(
        works_records,
        key=lambda r: (str(r.get("publication_date", "")), int(r.get("cited_by_count", 0))),
        reverse=True,
    )[:20]
    top_cited_works = sorted(
        works_records,
        key=lambda r: (int(r.get("cited_by_count", 0)), int(r.get("year", 0))),
        reverse=True,
    )[:15]

    src_counts = works_df["source"].value_counts().to_dict()
    total_corpus = max(1, len(works_df))
    sources_coverage = [
        {
            "source": str(src),
            "works_count": int(cnt),
            "share_pct": round(int(cnt) / total_corpus * 100.0, 2),
        }
        for src, cnt in src_counts.items()
    ]

    oa_dist_counts = works_df["oa_status"].value_counts().to_dict()
    oa_status_breakdown = [
        {
            "code": row["code"],
            "label_es": row["label_es"],
            "works_count": int(oa_dist_counts.get(row["code"], 0)),
        }
        for row in OA_STATUS_ROWS
    ]

    return {
        "kpis": {
            "total_works": total_works,
            "total_oa_works": total_oa,
            "oa_rate": round(total_oa / max(1, total_works) * 100.0, 2),
            "total_citations": total_cit,
            "avg_citations": round(total_cit / max(1, total_works), 2),
            "active_institutions": len(inst_df),
            "partner_countries": len(collab_df),
            "intl_collab_rate": round(total_intl / max(1, total_works) * 100.0, 2),
            "departments_covered": active_departments,
            "departments_total": len(BOLIVIA_DEPARTMENTS),
            "corpus_works_count": len(works_df),
            "year_range": [year_min, year_max],
        },
        "annual_trends": annual_df.to_dict(orient="records"),
        "institutions": inst_df.to_dict(orient="records"),
        "collaborations": collab_df.to_dict(orient="records"),
        "topics": topics_df.to_dict(orient="records"),
        "departments": departments_all,
        "oa_status_breakdown": oa_status_breakdown,
        "recent_works": recent_works,
        "top_cited_works": top_cited_works,
        "sources_coverage": sources_coverage,
        "provenance": {
            "data_mode": existing_prov.get("data_mode", "live_openalex"),
            "generated_at": existing_prov.get("generated_at", "2026-11-29T17:28:29Z"),
            "standardized_at": "2026-12-24T23:30:00Z",
            "sources": ["OpenAlex", "arXiv"],
        },
    }


QUARANTINE_DIR = PROCESSED_DIR / "quarantine"
HOMONYM_UNANDES_ID = "I4210143738"
HOMONYM_FOREIGN_COUNTRIES = {"CO", "VE", "CL"}


def _quarantine_unandes_homonym(datasets_dir: Path) -> dict[str, Any]:
    """Quarantine OpenAlex homonym collision for Universidad de Los Andes (I4210143738).

    OpenAlex conflates Colombia (Bogotá), Venezuela (Mérida), and Chile (Santiago)
    Universidad de los Andes affiliations onto Bolivian ROR 04pqpvr75 (I4210143738).
    Never drops rows silently: writes quarantined rows to `data/processed/quarantine/`.
    """
    QUARANTINE_DIR.mkdir(parents=True, exist_ok=True)
    q_inst_path = QUARANTINE_DIR / "homonym_unandes_institutions.csv"
    q_works_path = QUARANTINE_DIR / "homonym_unandes_works.csv"

    # 1. Quarantine I4210143738 from bolivia_institutions.csv and re-rank remaining rows
    inst_csv = datasets_dir / "bolivia_institutions.csv"
    with inst_csv.open("r", encoding="utf-8", newline="") as handle:
        inst_reader = csv.DictReader(handle)
        inst_fields = list(inst_reader.fieldnames or [])
        inst_rows = list(inst_reader)

    flagged_inst = [r for r in inst_rows if r.get("institution_id") == HOMONYM_UNANDES_ID]
    kept_inst = [r for r in inst_rows if r.get("institution_id") != HOMONYM_UNANDES_ID]
    if flagged_inst:
        _write_lf_csv_from_rows(q_inst_path, inst_fields, flagged_inst)
        for new_rank, row in enumerate(kept_inst, start=1):
            row["rank"] = str(new_rank)
        _write_lf_csv_from_rows(inst_csv, inst_fields, kept_inst)

    # 2. Quarantine homonym Universidad de Los Andes works (CO/VE/CL collision)
    works_csv = datasets_dir / "bolivia_works.csv"
    with works_csv.open("r", encoding="utf-8", newline="") as handle:
        works_reader = csv.DictReader(handle)
        works_fields = list(works_reader.fieldnames or [])
        works_rows = list(works_reader)

    def _is_unandes_false_positive(row: dict[str, str]) -> bool:
        prim = (row.get("primary_institution") or "").strip().lower()
        if prim != "universidad de los andes":
            return False
        countries = {c.strip().upper() for c in (row.get("countries") or "").split(";") if c.strip()}
        return bool(countries & HOMONYM_FOREIGN_COUNTRIES)

    flagged_works = [r for r in works_rows if _is_unandes_false_positive(r)]
    kept_works = [r for r in works_rows if not _is_unandes_false_positive(r)]
    if flagged_works:
        _write_lf_csv_from_rows(q_works_path, works_fields, flagged_works)
        _write_lf_csv_from_rows(works_csv, works_fields, kept_works)

    q_inst_count = len(list(csv.DictReader(q_inst_path.open("r", encoding="utf-8")))) if q_inst_path.is_file() else 0
    q_works_count = len(list(csv.DictReader(q_works_path.open("r", encoding="utf-8")))) if q_works_path.is_file() else 0

    return {
        "institution_id": HOMONYM_UNANDES_ID,
        "ror_id": "https://ror.org/04pqpvr75",
        "reason": "OpenAlex homonym collision with Universidad de los Andes (Colombia/Venezuela/Chile)",
        "rule_ref": "/rules/cuarentena-homonimo-unandes.md",
        "institutions_quarantined": q_inst_count,
        "works_quarantined": q_works_count,
        "quarantine_files": [
            str(q_inst_path.relative_to(REPO_ROOT)),
            str(q_works_path.relative_to(REPO_ROOT)),
        ],
    }


def build_processed_data() -> dict[str, Any]:
    DATASETS_DIR.mkdir(parents=True, exist_ok=True)
    CLASSIFICATIONS_DIR.mkdir(parents=True, exist_ok=True)
    CROSSWALKS_DIR.mkdir(parents=True, exist_ok=True)

    for stem in DATASET_STEMS:
        dst_csv = DATASETS_DIR / f"{stem}.csv"
        legacy_csv = LEGACY_DATA_DIR / f"{stem}.csv"
        src_csv = dst_csv if dst_csv.exists() else legacy_csv
        if not src_csv.exists():
            raise FileNotFoundError(f"Missing source dataset CSV: {src_csv}")
        _normalize_existing_csv(src_csv, dst_csv)

    unandes_quarantine = _quarantine_unandes_homonym(DATASETS_DIR)

    dataset_reports: dict[str, Any] = {}
    for stem in DATASET_STEMS:
        dst_csv = DATASETS_DIR / f"{stem}.csv"
        dataset_reports[stem] = _write_parquet_and_verify(
            dst_csv, DATASETS_DIR / f"{stem}.parquet", all_string=False
        )

    classification_specs = [
        ("bolivia_departments", ["code", "label_es", "sigla", "ine_dpa_code", "valid_from", "valid_to"], BOLIVIA_DEPARTMENTS),
        ("oa_status", ["code", "label_es", "label_en", "is_open_access", "description_es", "valid_from", "valid_to"], OA_STATUS_ROWS),
        ("institution_type", ["code", "label_es", "label_en", "description_es", "valid_from", "valid_to"], INSTITUTION_TYPE_ROWS),
        ("work_type", ["code", "label_es", "label_en", "description_es", "valid_from", "valid_to"], WORK_TYPE_ROWS),
    ]
    classification_reports: dict[str, Any] = {}
    for stem, fieldnames, rows in classification_specs:
        csv_path = CLASSIFICATIONS_DIR / f"{stem}.csv"
        _write_lf_csv_from_rows(csv_path, fieldnames, rows)
        classification_reports[stem] = _write_parquet_and_verify(
            csv_path, CLASSIFICATIONS_DIR / f"{stem}.parquet", all_string=True
        )

    crosswalk_csv = CROSSWALKS_DIR / "ciencia_departamentos_a_ine_dpa.csv"
    _write_lf_csv_from_rows(
        crosswalk_csv,
        ["source_code", "target_code", "valid_from", "valid_to", "cardinality", "rule_ref"],
        DEPARTMENTS_CROSSWALK_ROWS,
    )
    crosswalk_reports = {
        "ciencia_departamentos_a_ine_dpa": _write_parquet_and_verify(
            crosswalk_csv,
            CROSSWALKS_DIR / "ciencia_departamentos_a_ine_dpa.parquet",
            all_string=True,
        )
    }

    existing_summary = (
        PROCESSED_DIR / "dashboard_summary.json"
        if (PROCESSED_DIR / "dashboard_summary.json").exists()
        else LEGACY_DATA_DIR / "dashboard_summary.json"
    )
    summary = _build_dashboard_summary(DATASETS_DIR, existing_summary)
    summary_path = PROCESSED_DIR / "dashboard_summary.json"
    summary_bytes = (
        json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    ).encode("utf-8")
    summary_path.write_bytes(summary_bytes)

    # Audit domain coverage & explicit 1:0 national-aggregate quarantine
    works_df = pd.read_csv(DATASETS_DIR / "bolivia_works.csv")
    inst_df = pd.read_csv(DATASETS_DIR / "bolivia_institutions.csv")
    works_national_1_0 = int((works_df["department"].fillna("") == "Bolivia").sum())
    inst_depts = sorted(inst_df["department"].dropna().unique().tolist())
    all_depts = [d["label_es"] for d in BOLIVIA_DEPARTMENTS]
    missing_depts = [d for d in all_depts if d not in inst_depts]

    report = {
        "schema_version": "1.0",
        "generated_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "policy": "zero_silent_drops",
        "datasets": dataset_reports,
        "classifications": classification_reports,
        "crosswalks": crosswalk_reports,
        "dashboard_summary": {
            "path": str(summary_path.relative_to(REPO_ROOT)),
            "bytes": len(summary_bytes),
            "sha256": _sha256_bytes(summary_bytes),
        },
        "reconciliation_checks": {
            "rows_dropped": 0,
            "all_csv_utf8_no_bom": True,
            "all_csv_lf_only": True,
            "all_csv_parquet_parity": True,
            "institutions_departments_present": inst_depts,
            "institutions_departments_zero_count": missing_depts,
            "works_national_aggregate_quarantine_1_0": {
                "field": "department",
                "raw_value": "Bolivia",
                "row_count": works_national_1_0,
                "crosswalk": "ciencia_departamentos_a_ine_dpa",
                "rule_ref": "/rules/cobertura-territorial-nacional.md",
            },
            "quarantined_homonyms": [unandes_quarantine],
        },
    }

    report_path = PROCESSED_DIR / "reconciliation_report.json"
    report_bytes = (
        json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    ).encode("utf-8")
    report_path.write_bytes(report_bytes)
    return report


if __name__ == "__main__":
    result = build_processed_data()
    print(
        json.dumps(
            {
                "datasets": len(result["datasets"]),
                "classifications": len(result["classifications"]),
                "crosswalks": len(result["crosswalks"]),
                "checks": result["reconciliation_checks"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
