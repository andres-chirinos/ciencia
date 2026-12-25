"""Build the self-contained ODKN v0.4 / OKF v0.3 knowledge package under `knowledge/`.

Generates:
- `knowledge/index.md` & `knowledge/log.md`
- `knowledge/concepts/` (4 SKOS concepts)
- `knowledge/datasets/` (10 datasets with vendored CSV + Parquet + `datapackage.yaml`)
- `knowledge/services/` (8 API endpoints with vendored `openapi.yaml`)
- `knowledge/classifications/` (7 controlled vocabularies, `status: draft`, CSV + Parquet + `datapackage.yaml`)
- `knowledge/crosswalks/` (3 XKOS crosswalks with explicit `1:0` rules, `status: draft`)
- `knowledge/variables/` (14 Contract-First DRY variables bound via OKF `resource:` fragments, `status: draft`)
- `knowledge/rules/` (7 data-quality, quarantine, corroboration & territorial rules, `status: draft`)
- `knowledge/skills/` (`run-duckdb.md`, `status: draft`)
- `knowledge/computations/` (7 DuckDB `Attested Computation` concepts)
- `knowledge/metrics/` (`bolivia-science-kpis.md`)
- `knowledge/attesters/` (`sql_equality.py` + `index.md`)
- `knowledge/.odkn/{access,policy}/` (Layer 2 & Layer 3 sidecars for all 28 data/service concepts)

After running this script, run:
  odkn schema-index knowledge
  odkn profile knowledge
  (and generate knowledge/.odkn/manifest.json)
"""

from __future__ import annotations

import csv
import hashlib
import json
import shutil
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = REPO_ROOT / "data" / "processed"
KNOWLEDGE_DIR = REPO_ROOT / "knowledge"
LEGACY_CONNECTORS_DIR = REPO_ROOT / "connectors"
LEGACY_ATTESTERS_DIR = REPO_ROOT / "attesters"

GENERATED_AT = "2026-12-25T01:45:00Z"
HARVEST_AT = "2026-12-25T01:37:20Z"
CORE_AT = "2026-11-29T16:00:00Z"
AGENT_BY = "antigravity/ciencia-odkn-builder-0.3"
BASE_URI = "https://andres-chirinos.github.io/ciencia/knowledge/"
BOLIVIA_BBOX = [-69.64, -22.90, -57.45, -9.67]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_lf(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    cleaned = text.replace("\r\n", "\n").replace("\r", "\n")
    if cleaned and not cleaned.endswith("\n"):
        cleaned += "\n"
    path.write_bytes(cleaned.encode("utf-8"))


def _write_json(path: Path, data: Any) -> None:
    _write_lf(path, json.dumps(data, ensure_ascii=False, indent=2))


class _NoAliasSafeDumper(yaml.SafeDumper):
    def ignore_aliases(self, data: Any) -> bool:
        return True


def _write_yaml(path: Path, data: Any) -> None:
    dumped = yaml.dump(
        data,
        Dumper=_NoAliasSafeDumper,
        allow_unicode=True,
        sort_keys=False,
        width=100,
    )
    _write_lf(path, dumped)


def _write_frontmatter_md(path: Path, fm: dict[str, Any], body: str) -> None:
    fm_yaml = yaml.dump(
        fm,
        Dumper=_NoAliasSafeDumper,
        allow_unicode=True,
        sort_keys=False,
        width=100,
    ).strip()
    content = f"---\n{fm_yaml}\n---\n\n{body.strip()}\n"
    _write_lf(path, content)


def _copy_file(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def _assert_csv_headers_match(csv_path: Path, fields: list[dict[str, Any]]) -> None:
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        header = next(csv.reader(fh))
    declared = [f["name"] for f in fields]
    if header != declared:
        raise ValueError(
            f"Schema mismatch for {csv_path.name}:\n  disk:     {header}\n  declared: {declared}"
        )


def _build_datapackage(
    *,
    name: str,
    title: str,
    description: str,
    csv_filename: str,
    parquet_filename: str,
    resource_stem: str,
    fields: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "name": name,
        "title": title,
        "description": description,
        "version": "2.0.0",
        "licenses": [
            {
                "name": "CC-BY-4.0",
                "title": "Creative Commons Attribution 4.0 International",
                "path": "https://creativecommons.org/licenses/by/4.0/",
            }
        ],
        "resources": [
            {
                "name": f"{resource_stem}_csv",
                "path": csv_filename,
                "format": "csv",
                "mediatype": "text/csv",
                "encoding": "utf-8",
                "schema": {"fields": fields},
            },
            {
                "name": f"{resource_stem}_parquet",
                "path": parquet_filename,
                "format": "parquet",
                "mediatype": "application/vnd.apache.parquet",
                "schema": {"fields": fields},
            },
        ],
    }


DATASET_FIELDS: dict[str, list[dict[str, Any]]] = {
    "bolivia-annual": [
        {"name": "year", "type": "integer", "description": "Año calendario de publicación", "constraints": {"required": True, "unique": True}},
        {"name": "works_count", "type": "integer", "description": "Total de publicaciones bolivianas en el año"},
        {"name": "oa_works_count", "type": "integer", "description": "Publicaciones disponibles en acceso abierto"},
        {"name": "closed_works_count", "type": "integer", "description": "Publicaciones de acceso cerrado"},
        {"name": "oa_rate", "type": "number", "description": "Porcentaje de publicaciones en acceso abierto (%)"},
        {"name": "cited_by_count", "type": "integer", "description": "Citas acumuladas por las obras del año"},
        {"name": "avg_citations", "type": "number", "description": "Promedio de citas por publicación"},
        {"name": "intl_collab_works", "type": "integer", "description": "Publicaciones con coautoría internacional"},
        {"name": "intl_collab_rate", "type": "number", "description": "Porcentaje de colaboración internacional (%)"},
        {"name": "active_institutions", "type": "integer", "description": "Instituciones bolivianas activas en el año"},
    ],
    "bolivia-science-works": [
        {"name": "id", "type": "string", "description": "Identificador canónico de la obra", "constraints": {"required": True, "unique": True}},
        {"name": "openalex_id", "type": "string", "description": "Identificador de la obra en OpenAlex"},
        {"name": "doi", "type": "string", "description": "Digital Object Identifier normalizado"},
        {"name": "arxiv_id", "type": "string", "description": "Identificador arXiv cuando aplica"},
        {"name": "pmid", "type": "string", "description": "PubMed ID cuando aplica"},
        {"name": "title", "type": "string", "description": "Título de la publicación", "constraints": {"required": True}},
        {"name": "abstract", "type": "string", "description": "Resumen reconstruido de la publicación"},
        {"name": "authors", "type": "string", "description": "Lista de autores separada por punto y coma"},
        {"name": "institutions", "type": "string", "description": "Instituciones afiliadas separadas por punto y coma"},
        {"name": "primary_institution", "type": "string", "description": "Institución boliviana principal"},
        {"name": "department", "type": "string", "description": "Departamento de Bolivia de la institución principal o agregado nacional 'Bolivia'"},
        {"name": "countries", "type": "string", "description": "Códigos ISO-2 de países coautores"},
        {"name": "year", "type": "integer", "description": "Año de publicación"},
        {"name": "publication_date", "type": "string", "description": "Fecha ISO YYYY-MM-DD"},
        {"name": "venue", "type": "string", "description": "Revista científica o repositorio"},
        {"name": "primary_topic", "type": "string", "description": "Tópico o subárea temática principal"},
        {"name": "topics", "type": "string", "description": "Subtemas separados por punto y coma"},
        {"name": "is_open_access", "type": "boolean", "description": "Indicador de acceso abierto"},
        {"name": "oa_status", "type": "string", "description": "Modalidad de acceso abierto (diamond, gold, green, hybrid, bronze, closed)"},
        {"name": "oa_url", "type": "string", "description": "Enlace al texto completo en acceso abierto"},
        {"name": "url", "type": "string", "description": "Enlace canónico de la publicación"},
        {"name": "cited_by_count", "type": "integer", "description": "Total de citas recibidas"},
        {"name": "language", "type": "string", "description": "Idioma principal ISO-639-1"},
        {"name": "work_type", "type": "string", "description": "Tipo documental (article, preprint, review, etc.)"},
        {"name": "source", "type": "string", "description": "Fuente bibliográfica primaria"},
        {"name": "sources", "type": "string", "description": "Lista de fuentes que registran la obra separada por punto y coma"},
        {"name": "primary_institution_id", "type": "string", "description": "Identificador OpenAlex de la institución boliviana principal (vacío si no mapeada)"},
        {"name": "primary_ror_id", "type": "string", "description": "Identificador ROR canónico de la institución boliviana principal"},
        {"name": "codigo_ine_dep", "type": "string", "description": "Código departamental INE-DPA (01-09) o vacío cuando corresponde al agregado nacional 1:0"},
        {"name": "field_id", "type": "string", "description": "Identificador de disciplina amplia OpenAlex (11-36)"},
        {"name": "field_name", "type": "string", "description": "Nombre canónico de la disciplina científica OpenAlex"},
        {"name": "sources_count", "type": "integer", "description": "Número de fuentes bibliográficas independientes que corroboran la obra"},
        {"name": "corroborated_sources", "type": "string", "description": "Códigos canónicos ordenados de las fuentes corroborantes separados por punto y coma"},
        {"name": "is_scielo_bolivia", "type": "boolean", "description": "Indicador de pertenencia a revistas o cosecha SciELO Bolivia"},
        {"name": "pmcid", "type": "string", "description": "Identificador de texto completo en Europe PMC / PubMed Central"},
        {"name": "funder_names", "type": "string", "description": "Entidades financiadoras declaradas separadas por punto y coma"},
        {"name": "license", "type": "string", "description": "Licencia SPDX/Creative Commons normalizada"},
        {"name": "orcid_count", "type": "integer", "description": "Número de autores con identificador ORCID verificado en la obra"},
    ],
    "bolivia-institutions": [
        {"name": "institution_id", "type": "string", "description": "Identificador OpenAlex de la institución", "constraints": {"required": True, "unique": True}},
        {"name": "name", "type": "string", "description": "Nombre oficial de la institución", "constraints": {"required": True}},
        {"name": "short_name", "type": "string", "description": "Sigla o nombre corto editorial único"},
        {"name": "ror_id", "type": "string", "description": "Identificador persistente ROR (https://ror.org/...)"},
        {"name": "city", "type": "string", "description": "Ciudad sede principal"},
        {"name": "department", "type": "string", "description": "Departamento de Bolivia"},
        {"name": "codigo_ine_dep", "type": "string", "description": "Código oficial INE-DPA del departamento (01-09)"},
        {"name": "country_code", "type": "string", "description": "Código ISO-2 del país (BO)"},
        {"name": "institution_type", "type": "string", "description": "Categoría institucional (education, government, archive, other)"},
        {"name": "works_count", "type": "integer", "description": "Total de publicaciones atribuidas en OpenAlex"},
        {"name": "oa_works_count", "type": "integer", "description": "Publicaciones institucionales en acceso abierto"},
        {"name": "oa_rate", "type": "number", "description": "Porcentaje observado de acceso abierto (%)"},
        {"name": "cited_by_count", "type": "integer", "description": "Total de citas institucionales acumuladas"},
        {"name": "avg_citations", "type": "number", "description": "Promedio de citas por publicación"},
        {"name": "h_index_est", "type": "integer", "description": "Índice h estimado"},
        {"name": "top_discipline", "type": "string", "description": "Área temática principal de especialización"},
        {"name": "rank", "type": "integer", "description": "Posición ordinal por volumen de producción verificada"},
        {"name": "intl_collab_rate", "type": "number", "description": "Porcentaje observado de coautoría internacional (%)"},
        {"name": "orcid_researchers_count", "type": "integer", "description": "Perfiles públicos ORCID vinculados al identificador ROR institucional"},
        {"name": "scielo_works_count", "type": "integer", "description": "Obras de la institución registradas en SciELO Bolivia dentro del corpus"},
        {"name": "corpus_works_count", "type": "integer", "description": "Obras de la institución presentes en el corpus verificado bolivia_works"},
    ],
    "bolivia-collaborations": [
        {"name": "country_code", "type": "string", "description": "Código ISO-2 del país socio", "constraints": {"required": True, "unique": True}},
        {"name": "country_name", "type": "string", "description": "Nombre del país socio en español"},
        {"name": "region_code", "type": "string", "description": "Código macro-regional armonizado (FK partner-regions)"},
        {"name": "region", "type": "string", "description": "Nombre de la región geográfica en español"},
        {"name": "shared_works_count", "type": "integer", "description": "Publicaciones coautoradas con instituciones bolivianas"},
        {"name": "oa_shared_works_count", "type": "integer", "description": "Publicaciones coautoradas en acceso abierto"},
        {"name": "oa_rate", "type": "number", "description": "Tasa de acceso abierto de la colaboración (%)"},
        {"name": "cited_by_count", "type": "integer", "description": "Citas acumuladas en obras compartidas"},
        {"name": "avg_citations", "type": "number", "description": "Promedio de citas por publicación compartida"},
        {"name": "share_of_intl_pct", "type": "number", "description": "Participación porcentual sobre las colaboraciones internacionales (%)"},
        {"name": "top_shared_discipline", "type": "string", "description": "Disciplina científica predominante en la colaboración"},
    ],
    "bolivia-topics": [
        {"name": "topic_id", "type": "string", "description": "Identificador de campo disciplinar OpenAlex (11-36)", "constraints": {"required": True, "unique": True}},
        {"name": "topic_name", "type": "string", "description": "Nombre de la disciplina o área temática"},
        {"name": "field_name", "type": "string", "description": "Nombre canónico de campo científico OpenAlex"},
        {"name": "works_count", "type": "integer", "description": "Total de publicaciones en la disciplina"},
        {"name": "oa_works_count", "type": "integer", "description": "Publicaciones en acceso abierto en la disciplina"},
        {"name": "oa_rate", "type": "number", "description": "Porcentaje de acceso abierto en la disciplina (%)"},
        {"name": "cited_by_count", "type": "integer", "description": "Total de citas recibidas en la disciplina"},
        {"name": "avg_citations", "type": "number", "description": "Promedio de citas por publicación"},
        {"name": "share_pct", "type": "number", "description": "Participación porcentual sobre la producción nacional (%)"},
        {"name": "growth_2015_2025_pct", "type": "number", "description": "Variación porcentual observada entre 2015 y 2025 (%)"},
    ],
    "bolivia-dept-disciplines": [
        {"name": "codigo_ine_dep", "type": "string", "description": "Código oficial INE-DPA del departamento (01-09)", "constraints": {"required": True}},
        {"name": "department", "type": "string", "description": "Nombre oficial del departamento"},
        {"name": "sigla", "type": "string", "description": "Sigla departamental de tres letras"},
        {"name": "field_id", "type": "string", "description": "Identificador de disciplina OpenAlex (FK scientific-fields)", "constraints": {"required": True}},
        {"name": "field_name", "type": "string", "description": "Nombre canónico de la disciplina"},
        {"name": "works_count", "type": "integer", "description": "Publicaciones del departamento en la disciplina"},
        {"name": "oa_works_count", "type": "integer", "description": "Publicaciones en acceso abierto"},
        {"name": "oa_rate", "type": "number", "description": "Tasa de acceso abierto (%)"},
        {"name": "cited_by_count", "type": "integer", "description": "Citas acumuladas del cruce departamento-disciplina"},
        {"name": "institutions_count", "type": "integer", "description": "Instituciones bolivianas verificadas activas en el cruce"},
        {"name": "dept_share_pct", "type": "number", "description": "Participación de la disciplina dentro del departamento (%)"},
        {"name": "rca_index", "type": "number", "description": "Índice de Ventaja Comparativa Revelada (RCA) departamental"},
    ],
    "bolivia-inst-disciplines": [
        {"name": "institution_id", "type": "string", "description": "Identificador OpenAlex de la institución (FK bolivia_institutions)", "constraints": {"required": True}},
        {"name": "short_name", "type": "string", "description": "Sigla o nombre corto institucional"},
        {"name": "codigo_ine_dep", "type": "string", "description": "Código oficial INE-DPA del departamento (01-09)"},
        {"name": "department", "type": "string", "description": "Departamento sede de la institución"},
        {"name": "field_id", "type": "string", "description": "Identificador de disciplina OpenAlex (FK scientific-fields)", "constraints": {"required": True}},
        {"name": "field_name", "type": "string", "description": "Nombre canónico de la disciplina"},
        {"name": "works_count", "type": "integer", "description": "Publicaciones de la institución en la disciplina"},
        {"name": "oa_works_count", "type": "integer", "description": "Publicaciones en acceso abierto"},
        {"name": "oa_rate", "type": "number", "description": "Tasa de acceso abierto (%)"},
        {"name": "cited_by_count", "type": "integer", "description": "Citas acumuladas en la disciplina"},
        {"name": "inst_share_pct", "type": "number", "description": "Participación de la disciplina sobre la producción de la institución (%)"},
    ],
    "bolivia-inst-collaborations": [
        {"name": "institution_id", "type": "string", "description": "Identificador OpenAlex de la institución (FK bolivia_institutions)", "constraints": {"required": True}},
        {"name": "short_name", "type": "string", "description": "Sigla o nombre corto institucional"},
        {"name": "codigo_ine_dep", "type": "string", "description": "Código oficial INE-DPA del departamento (01-09)"},
        {"name": "department", "type": "string", "description": "Departamento sede de la institución"},
        {"name": "country_code", "type": "string", "description": "Código ISO-2 del país socio", "constraints": {"required": True}},
        {"name": "country_name", "type": "string", "description": "Nombre del país socio en español"},
        {"name": "region_code", "type": "string", "description": "Código macro-regional (FK partner-regions)"},
        {"name": "region", "type": "string", "description": "Nombre de la región en español"},
        {"name": "shared_works_count", "type": "integer", "description": "Publicaciones coautoradas entre la institución y el país socio"},
        {"name": "oa_shared_works_count", "type": "integer", "description": "Publicaciones compartidas en acceso abierto"},
        {"name": "oa_rate", "type": "number", "description": "Tasa de acceso abierto de la colaboración institucional (%)"},
        {"name": "cited_by_count", "type": "integer", "description": "Citas acumuladas en publicaciones compartidas"},
        {"name": "inst_collab_share_pct", "type": "number", "description": "Participación del país socio en las colaboraciones de la institución (%)"},
    ],
    "bolivia-source-coverage": [
        {"name": "source_code", "type": "string", "description": "Código canónico de la fuente bibliográfica (FK bibliographic-sources)", "constraints": {"required": True, "unique": True}},
        {"name": "source_label_es", "type": "string", "description": "Nombre editorial de la fuente en español"},
        {"name": "source_role", "type": "string", "description": "Rol funcional de la fuente en el ecosistema federado"},
        {"name": "harvest_status", "type": "string", "description": "Estado operativo de cosecha (active, enrichment, limited)"},
        {"name": "works_total", "type": "integer", "description": "Total de registros o perfiles cosechados desde la fuente"},
        {"name": "unique_works_count", "type": "integer", "description": "Obras presentes únicamente en esta fuente dentro del corpus"},
        {"name": "corroborated_works_count", "type": "integer", "description": "Obras confirmadas por al menos dos fuentes independientes"},
        {"name": "corroboration_rate", "type": "number", "description": "Porcentaje de obras corroboradas por múltiples fuentes (%)"},
        {"name": "oa_works_count", "type": "integer", "description": "Obras en acceso abierto dentro de la fuente"},
        {"name": "oa_rate", "type": "number", "description": "Tasa de acceso abierto de la fuente (%)"},
        {"name": "with_doi_pct", "type": "number", "description": "Porcentaje de registros con DOI válido (%)"},
        {"name": "with_orcid_pct", "type": "number", "description": "Porcentaje de registros con ORCID verificado (%)"},
        {"name": "last_harvest_at", "type": "string", "description": "Marca temporal ISO-8601 UTC de la última cosecha"},
    ],
    "bolivia-institution-audit": [
        {"name": "institution_id", "type": "string", "description": "Identificador OpenAlex auditado", "constraints": {"required": True, "unique": True}},
        {"name": "name", "type": "string", "description": "Nombre de la institución en OpenAlex"},
        {"name": "ror_id", "type": "string", "description": "Identificador ROR asociado"},
        {"name": "department", "type": "string", "description": "Departamento boliviano verificado o asignado"},
        {"name": "codigo_ine_dep", "type": "string", "description": "Código oficial INE-DPA (01-09)"},
        {"name": "audit_status", "type": "string", "description": "Resultado de auditoría (verified, quarantined_homonym, unmapped_label)"},
        {"name": "raw_works_count", "type": "integer", "description": "Total de obras crudas atribuidas en OpenAlex antes de auditoría"},
        {"name": "retained_works_count", "type": "integer", "description": "Total de obras retenidas en el directorio verificado"},
        {"name": "quarantined_works_count", "type": "integer", "description": "Total de obras aisladas en cuarentena por homonimia"},
        {"name": "precision_estimate_pct", "type": "number", "description": "Precisión estimada mediante muestreo de afiliaciones crudas (%)"},
        {"name": "homonym_countries", "type": "string", "description": "Códigos ISO-2 de países extranjeros en colisión homónima"},
        {"name": "quarantine_file", "type": "string", "description": "Ruta relativa en el repositorio al archivo de cuarentena"},
        {"name": "rule_ref", "type": "string", "description": "Ruta normativa dentro del paquete (/rules/...) aplicable al registro"},
    ],
}

CROSSWALK_FIELDS: list[dict[str, Any]] = [
    {"name": "source_code", "type": "string", "title": "Código o etiqueta fuente"},
    {"name": "target_code", "type": "string", "title": "Código o URI destino"},
    {"name": "valid_from", "type": "date", "title": "Inicio de vigencia"},
    {"name": "valid_to", "type": "string", "title": "Fin de vigencia (vacío si vigente)"},
    {"name": "cardinality", "type": "string", "title": "Cardinalidad XKOS"},
    {"name": "rule_ref", "type": "string", "title": "Regla normativa de respaldo"},
]


def _write_tabular_sidecars(section: str, slug: str, stem: str, max_bytes_hint: int) -> None:
    _write_json(
        KNOWLEDGE_DIR / ".odkn" / "access" / section / f"{slug}.access.json",
        {
            "schema_version": "0.4",
            "concept_id": f"{section}/{slug}",
            "resources": [
                {
                    "id": f"{slug}-csv",
                    "access_kind": "tabular-descriptor",
                    "distribution_ref": f"{section}/{slug}/{stem}.csv",
                    "contract_ref": f"{section}/{slug}/datapackage.yaml",
                    "connector_id": "duckdb-tabular",
                    "max_bytes_hint": max_bytes_hint,
                }
            ],
        },
    )
    _write_json(
        KNOWLEDGE_DIR / ".odkn" / "policy" / section / f"{slug}.policy.json",
        {
            "schema_version": "0.3",
            "concept_id": f"{section}/{slug}",
            "authoritative": False,
            "access_tier_hint": "L0",
            "client_guardrails": {
                "allow_external_llm_context": True,
                "has_personal_data": False,
            },
        },
    )


def build_knowledge() -> None:
    # Preserve openapi.yaml and sql_equality.py before cleaning/rebuilding knowledge/
    preserved_openapi: dict[str, bytes] = {}
    for slug in (
        "openalex",
        "arxiv",
        "crossref",
        "semantic-scholar",
        "europepmc",
        "scielo",
        "orcid",
        "federated-search",
    ):
        for candidate in (
            KNOWLEDGE_DIR / "services" / slug / "openapi.yaml",
            LEGACY_CONNECTORS_DIR / slug / "openapi.yaml",
        ):
            if candidate.exists():
                preserved_openapi[slug] = candidate.read_bytes()
                break
        if slug not in preserved_openapi:
            raise FileNotFoundError(f"Missing openapi.yaml for service {slug}")

    attester_code: bytes | None = None
    for candidate in (
        KNOWLEDGE_DIR / "attesters" / "sql_equality.py",
        LEGACY_ATTESTERS_DIR / "sql_equality.py",
    ):
        if candidate.exists():
            attester_code = candidate.read_bytes()
            break
    if attester_code is None:
        raise FileNotFoundError("Missing sql_equality.py attester")

    if KNOWLEDGE_DIR.exists():
        shutil.rmtree(KNOWLEDGE_DIR)
    KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Root index.md & log.md
    _write_frontmatter_md(
        KNOWLEDGE_DIR / "index.md",
        {
            "okf_version": "0.3",
            "title": "Ciencia Abierta Bolivia — Paquete de Conocimiento ODKN",
            "description": "Paquete autocontenido ODKN v0.4 / OKF v0.3 de producción científica boliviana con 10 datasets tabulares, 8 servicios bibliográficos OpenAPI, 7 clasificaciones controladas, 3 crosswalks XKOS (INE-DPA, ROR, OpenAlex), 14 variables DRY, 7 reglas normativas y 7 cómputos atestiguados en DuckDB.",
            "license": "CC-BY-4.0",
            "x-odkn": {
                "base_uri": BASE_URI,
                "tlp_ceiling": "TLP:CLEAR",
                "trust_policy": "gradual",
                "type_map": {
                    "Classification": "data",
                    "Crosswalk": "data",
                },
                "prefixes": {
                    "ciencia": BASE_URI,
                    "ine-dpa": "https://datos.bo/bundles/ine-dpa/",
                    "dct": "http://purl.org/dc/terms/",
                    "dcat": "http://www.w3.org/ns/dcat#",
                    "skos": "http://www.w3.org/2004/02/skos/core#",
                    "prov": "http://www.w3.org/ns/prov#",
                    "qudt": "http://qudt.org/vocab/unit/",
                    "schema": "https://schema.org/",
                    "wd": "https://www.wikidata.org/wiki/",
                    "ror": "https://ror.org/",
                    "orcid": "https://orcid.org/",
                    "doi": "https://doi.org/",
                    "openalex": "https://openalex.org/",
                    "scielo": "https://scielo.org/",
                },
            },
        },
        """# Ciencia Abierta Bolivia — Paquete de Conocimiento ODKN

Paquete reproducible y autocontenido conforme a **OKF v0.3** y **ODKN v0.4** para analítica bibliométrica de Bolivia, diseñado para interoperar offline con el DataMesh boliviano (`datos-bo/ine-dpa`), ROR, ORCID, SciELO Bolivia y OpenAlex.

## Navegación del paquete

- [Conceptos de dominio (`concepts/`, 4)](./concepts/index.md)
- [Conjuntos de datos (`datasets/`, 10)](./datasets/index.md)
- [Servicios bibliográficos (`services/`, 8)](./services/index.md)
- [Clasificaciones controladas (`classifications/`, 7)](./classifications/index.md)
- [Correspondencias XKOS (`crosswalks/`, 3)](./crosswalks/index.md)
- [Variables Contract-First (`variables/`, 14)](./variables/index.md)
- [Reglas de calidad y gobernanza (`rules/`, 7)](./rules/index.md)
- [Cómputos atestiguados (`computations/`, 7)](./computations/index.md)
- [Métricas del observatorio (`metrics/`, 1)](./metrics/index.md)
- [Guías de ejecución (`skills/`, 1)](./skills/index.md)
- [Atestiguadores deterministas (`attesters/`, 1)](./attesters/index.md)
- [Bitácora de cambios (`log.md`)](./log.md)""",
    )

    _write_lf(
        KNOWLEDGE_DIR / "log.md",
        """# Bitácora de cambios — Ciencia Abierta Bolivia

## 2026-12-25

- Completada la auditoría institucional nacional con **47 instituciones bolivianas verificadas** cubriendo los **9/9 departamentos INE-DPA (`01`–`09`)** —incorporando Tarija (`06`: UAJMS, Hospital Fray Quebracho, FAUTAPO) y Pando (`09`: UAP)— y **24,132 perfiles ORCID** vinculados por ROR, junto con tasas reales de acceso abierto (`oa_rate`) y colaboración internacional (`intl_collab_rate`).
- Puestos en cuarentena auditable (cero descartes silenciosos) **8 instituciones homónimas** (`I120753068`, `I4210143738`, `I4210146931`, `I4210107451`, `I4210108197`, `I4210149083`, `I4210133381`, `I4210123397`), **16 publicaciones homónimas** (`data/processed/quarantine/homonym_works.csv`) y **8 falsos positivos de arXiv** del autor `Bolivia Cuevas-Otahola` (`data/processed/quarantine/false_positive_arxiv_works.csv`).
- Enriquecido el corpus verificado `bolivia-science-works` a **505 publicaciones** (38 columnas) con **340/505 obras corroboradas en múltiples fuentes (`67.33%`)** integrando OpenAlex, Crossref, Europe PMC, SciELO Bolivia (86 artículos 100% diamante), arXiv (51 preimpresiones), Semantic Scholar y ORCID, con 341 obras atribuidas a los 9 departamentos y 164 en agregado nacional explícito `1:0`.
- Añadidos **5 nuevos conjuntos de datos multidimensionales** (`bolivia-dept-disciplines`, `bolivia-inst-disciplines`, `bolivia-inst-collaborations`, `bolivia-source-coverage`, `bolivia-institution-audit`), **3 nuevas clasificaciones** (`bibliographic-sources`, `scientific-fields`, `partner-regions`), **2 nuevos crosswalks XKOS** (`ciencia-instituciones-a-ror` con 56 filas y `ciencia-disciplinas-a-openalex` con 27 filas), **6 nuevas variables DRY** (`codigo-ine-dep`, `ror-id`, `scientific-field`, `bibliographic-source`, `corroboration-count`, `rca-specialization`), **4 nuevas reglas normativas** (`cuarentena-homonimos-institucionales`, `corroboracion-multifuente`, `afiliacion-institucional-no-mapeada`, `clasificacion-disciplinar-abierta`) y **4 nuevos cómputos atestiguados en DuckDB** (`dept-discipline-matrix-bo`, `institution-profile-bo`, `source-corroboration-bo`, `works-territorial-coverage-bo`).
- Incorporados los prefijos CURIE `orcid:`, `doi:`, `openalex:` y `scielo:` en `knowledge/index.md`, ampliados los sidecars `.odkn/{access,policy}` a 28 pares (10 datasets, 8 servicios, 7 clasificaciones y 3 crosswalks) y actualizada la línea de derivación en `metrics/bolivia-science-kpis.md`.

## 2026-12-24

- Añadida la regla normativa `rules/cuarentena-homonimo-unandes.md` y puestos en cuarentena explícita (`data/processed/quarantine/`) la institución `I4210143738` (UNANDES Bolivia conflada por OpenAlex con Universidad de los Andes de Colombia, Venezuela y Chile) y 12 publicaciones homónimas asociadas (quedan 24 instituciones y 168 publicaciones verificadas).
- Migrado el paquete ODKN v0.4 / OKF v0.3 a un bundle 100% autocontenido en `knowledge/` con `base_uri` canónico `https://andres-chirinos.github.io/ciencia/knowledge/` listo para registro en `datos-bo/bundles.yaml`.
- Añadidos espejos Parquet junto a CSV UTF-8 sin BOM / LF dentro de `knowledge/datasets/`, `knowledge/classifications/` y `knowledge/crosswalks/`.
- Reubicados los 8 conectores bibliográficos en `knowledge/services/` y añadidos 4 vocabularios en `knowledge/classifications/`, el crosswalk XKOS `ciencia-departamentos-a-ine-dpa` (con manejo explícito `1:0` para `"Bolivia"`), 8 variables Contract-First en `knowledge/variables/`, 3 reglas normativas en `knowledge/rules/` y la guía `knowledge/skills/run-duckdb.md` (artefactos Tier 2 en `status: draft` para revisión humana).

## 2026-12-13

- Migración inicial desde el formato heredado OKF v0.4.1 (`okf.yaml`) hacia ODKN v0.4 / OKF v0.3 (`index.md`, sidecars `.odkn/access/`, `.odkn/policy/`, `.odkn/drift/`, `.odkn/manifest.json`, `.gitattributes`, `bolivia-annual` y `attesters/sql_equality.py`).

## 2026-11-29

- Publicación inicial del catálogo federado de ciencia abierta de Bolivia con cosecha OpenAlex + arXiv (2010–2026), instituciones bolivianas, 20 países socios y 15 disciplinas científicas.""",
    )

    # 2. Concepts (4)
    concepts_spec = [
        (
            "bolivia",
            "Estado Plurinacional de Bolivia",
            "Entidad geográfica soberana de América del Sur (ISO 3166-1 alpha-2: BO, 9 departamentos INE-DPA 01-09) que delimita el alcance territorial de la producción científica analizada.",
            ["bolivia", "geography", "country", "latam", "TLP:CLEAR"],
            {"pref_label": {"es": "Bolivia", "en": "Bolivia"}, "alt_label": {"es": ["Estado Plurinacional de Bolivia", "BO"]}},
            [
                {"predicate": "skos:exactMatch", "ref": "wd:Q750"},
                {"predicate": "skos:related", "path": "/classifications/bolivia-departments.md"},
                {"predicate": "dct:conformsTo", "ref": "ine-dpa:departamentos"},
            ],
            """# Estado Plurinacional de Bolivia (`BO`)

Concepto territorial de referencia del observatorio. Agrupa la producción científica con afiliación institucional boliviana (`country_code = BO`), organizada administrativamente en los 9 departamentos oficiales del INE (`01` Chuquisaca a `09` Pando).

- [Clasificación de departamentos](../classifications/bolivia-departments.md)
- [Crosswalk departamental INE-DPA](../crosswalks/ciencia-departamentos-a-ine-dpa.md)
- [Instituciones bolivianas](../datasets/bolivia-institutions.md)""",
        ),
        (
            "open-access",
            "Acceso Abierto",
            "Disponibilidad gratuita, inmediata y permanente de la literatura científica revisada por pares y preimpresiones en modalidades diamante, dorada, verde, híbrida o bronce.",
            ["open-access", "open-science", "publishing", "TLP:CLEAR"],
            {"pref_label": {"es": "Acceso Abierto", "en": "Open Access"}, "alt_label": {"es": ["Ciencia Abierta", "Acceso Libre"]}},
            [
                {"predicate": "skos:exactMatch", "ref": "wd:Q232932"},
                {"predicate": "skos:related", "path": "/classifications/oa-status.md"},
                {"predicate": "skos:related", "path": "/variables/oa-status.md"},
            ],
            """# Acceso Abierto

Principio editorial y de infraestructura científica que garantiza lectura y reutilización sin barreras de suscripción. En este paquete se desagrega en seis estados controlados (`diamond`, `gold`, `green`, `hybrid`, `bronze`, `closed`).

- [Clasificación de modalidad de acceso](../classifications/oa-status.md)
- [Variable `oa_status`](../variables/oa-status.md)
- [Variable `oa_rate`](../variables/oa-rate.md)""",
        ),
        (
            "research-institution",
            "Institución de Investigación",
            "Universidad, centro académico, repositorio o entidad pública con afiliación verificable (ROR / OpenAlex) que produce investigación científica en Bolivia.",
            ["institution", "university", "ror", "bolivia", "TLP:CLEAR"],
            {"pref_label": {"es": "Institución de Investigación", "en": "Research Institution"}, "alt_label": {"es": ["Universidad", "Centro de Investigación"]}},
            [
                {"predicate": "skos:exactMatch", "ref": "wd:Q31855"},
                {"predicate": "skos:related", "path": "/classifications/institution-type.md"},
                {"predicate": "skos:related", "path": "/datasets/bolivia-institutions.md"},
                {"predicate": "skos:related", "path": "/crosswalks/ciencia-instituciones-a-ror.md"},
            ],
            """# Institución de Investigación

Entidad organizacional con afiliación académica o técnica en Bolivia, identificada mediante su identificador OpenAlex y su registro ROR cuando está disponible.

- [Dataset de instituciones](../datasets/bolivia-institutions.md)
- [Auditoría institucional](../datasets/bolivia-institution-audit.md)
- [Crosswalk institucional a ROR](../crosswalks/ciencia-instituciones-a-ror.md)
- [Clasificación de tipos de institución](../classifications/institution-type.md)""",
        ),
        (
            "scientific-publication",
            "Publicación Científica",
            "Obra académica o técnica (artículo, preimpresión, revisión, libro, ponencia, tesis o conjunto de datos) con metadatos bibliográficos y citas rastreables.",
            ["publication", "scholarly-article", "bibliography", "TLP:CLEAR"],
            {"pref_label": {"es": "Publicación Científica", "en": "Scientific Publication"}, "alt_label": {"es": ["Artículo Científico", "Obra Académica"]}},
            [
                {"predicate": "skos:exactMatch", "ref": "wd:Q591041"},
                {"predicate": "skos:related", "path": "/classifications/work-type.md"},
                {"predicate": "skos:related", "path": "/datasets/bolivia-science-works.md"},
                {"predicate": "skos:related", "path": "/rules/corroboracion-multifuente.md"},
            ],
            """# Publicación Científica

Unidad bibliográfica básica del corpus nacional, armonizada y corroborada entre fuentes abiertas (OpenAlex, Crossref, Europe PMC, SciELO Bolivia, arXiv, Semantic Scholar y ORCID) siguiendo las reglas de deduplicación federada y corroboración multifuente.

- [Dataset de publicaciones](../datasets/bolivia-science-works.md)
- [Cobertura por fuente](../datasets/bolivia-source-coverage.md)
- [Clasificación de tipos de obra](../classifications/work-type.md)
- [Regla de deduplicación](../rules/deduplicacion-federada.md)
- [Regla de corroboración multifuente](../rules/corroboracion-multifuente.md)""",
        ),
    ]

    _write_lf(
        KNOWLEDGE_DIR / "concepts" / "index.md",
        """# Conceptos de dominio

- [Estado Plurinacional de Bolivia](./bolivia.md)
- [Acceso Abierto](./open-access.md)
- [Institución de Investigación](./research-institution.md)
- [Publicación Científica](./scientific-publication.md)""",
    )
    for slug, title, desc, tags, labels, relations, body in concepts_spec:
        _write_frontmatter_md(
            KNOWLEDGE_DIR / "concepts" / f"{slug}.md",
            {
                "type": "Concept",
                "title": title,
                "description": desc,
                "tags": tags,
                "status": "stable",
                "generated": {"by": "biblio-okf/0.1.0", "at": CORE_AT},
                "x-odkn": {"labels": labels, "relations": relations},
            },
            body,
        )

    # 3. Rules (7, Tier 2 -> status: draft)
    _write_lf(
        KNOWLEDGE_DIR / "rules" / "index.md",
        """# Reglas de calidad y gobernanza

- [Cobertura territorial nacional y cuarentena `1:0`](./cobertura-territorial-nacional.md)
- [Cuarentena de homónimo institucional UNANDES (`I4210143738`)](./cuarentena-homonimo-unandes.md)
- [Cuarentena de homónimos institucionales y falsos positivos de arXiv](./cuarentena-homonimos-institucionales.md)
- [Deduplicación federada de publicaciones](./deduplicacion-federada.md)
- [Corroboración multifuente de publicaciones](./corroboracion-multifuente.md)
- [Afiliación institucional no mapeada (`1:0`)](./afiliacion-institucional-no-mapeada.md)
- [Clasificación disciplinar abierta (`1:0`)](./clasificacion-disciplinar-abierta.md)""",
    )

    _write_frontmatter_md(
        KNOWLEDGE_DIR / "rules" / "cuarentena-homonimo-unandes.md",
        {
            "type": "Rule",
            "title": "Regla de cuarentena por homonimia institucional UNANDES (I4210143738)",
            "description": "Documenta el caso fundacional de exclusión auditable hacia cuarentena del identificador OpenAlex I4210143738 (Universidad de Los Andes, La Paz) debido a colisión homónima con Colombia, Venezuela y Chile.",
            "tags": ["rule", "data-quality", "disambiguation", "quarantine", "TLP:CLEAR"],
            "status": "draft",
            "generated": {"by": AGENT_BY, "at": GENERATED_AT},
            "sources": [
                {
                    "id": "bolivia-inst-dp-q",
                    "resource": "/datasets/bolivia-institutions/datapackage.yaml",
                    "title": "Contrato Frictionless de instituciones científicas de Bolivia",
                },
                {
                    "id": "bolivia-works-dp-q",
                    "resource": "/datasets/bolivia-science-works/datapackage.yaml",
                    "title": "Contrato Frictionless de publicaciones científicas de Bolivia",
                },
            ],
            "x-odkn": {
                "labels": {
                    "pref_label": {
                        "es": "Cuarentena de homonimia UNANDES (I4210143738)",
                        "en": "UNANDES homonym disambiguation quarantine rule",
                    }
                },
                "relations": [
                    {"predicate": "skos:related", "path": "/rules/cuarentena-homonimos-institucionales.md"},
                    {"predicate": "skos:related", "path": "/datasets/bolivia-institution-audit.md"},
                    {"predicate": "skos:related", "path": "/datasets/bolivia-institutions.md"},
                    {"predicate": "skos:related", "path": "/datasets/bolivia-science-works.md"},
                    {"predicate": "skos:related", "path": "/concepts/research-institution.md"},
                ],
            },
        },
        """# Regla de cuarentena por homonimia institucional UNANDES (`I4210143738`)

## Hallazgo de auditoría

El algoritmo de desambiguación de afiliaciones de OpenAlex asigna al identificador boliviano `I4210143738` (`Universidad de Los Andes`, La Paz, ROR `https://ror.org/04pqpvr75`, precisión muestral `0.0%`) miles de publicaciones pertenecientes a instituciones homónimas en **Colombia** (Bogotá), **Venezuela** (Mérida) y **Chile** (Santiago).

## Acción normativa (cero descartes silenciosos)

1. **Directorio institucional**[^bolivia-inst-dp-q]: `I4210143738` permanece excluido de `bolivia_institutions` y preservado en `data/processed/quarantine/homonym_unandes_institutions.csv` y en la auditoría ampliada [cuarentena-homonimos-institucionales](./cuarentena-homonimos-institucionales.md).
2. **Corpus de publicaciones**[^bolivia-works-dp-q]: Las 12 publicaciones homónimas de UNANDES permanecen registradas en `data/processed/quarantine/homonym_unandes_works.csv` y `data/processed/quarantine/homonym_works.csv`.
3. **Reincorporación futura**: Solo podrá reincorporarse producción de UNANDES Bolivia tras desambiguación explícita por ciudad (`La Paz`, Bolivia) y revisión humana.""",
    )

    _write_frontmatter_md(
        KNOWLEDGE_DIR / "rules" / "cuarentena-homonimos-institucionales.md",
        {
            "type": "Rule",
            "title": "Regla de cuarentena de homónimos institucionales y falsos positivos de arXiv",
            "description": "Gobierna el aislamiento auditable de 8 instituciones homónimas en OpenAlex BO, 16 obras homónimas y 8 falsos positivos de arXiv del autor Bolivia Cuevas-Otahola, garantizando cero descartes silenciosos.",
            "tags": ["rule", "data-quality", "disambiguation", "quarantine", "ror", "TLP:CLEAR"],
            "status": "draft",
            "generated": {"by": AGENT_BY, "at": GENERATED_AT},
            "sources": [
                {
                    "id": "audit-dp",
                    "resource": "/datasets/bolivia-institution-audit/datapackage.yaml",
                    "title": "Contrato Frictionless de auditoría forense institucional",
                },
                {
                    "id": "cw-ror-dp",
                    "resource": "/crosswalks/ciencia-instituciones-a-ror/datapackage.yaml",
                    "title": "Contrato Frictionless del crosswalk instituciones a ROR",
                },
                {
                    "id": "works-dp-hom",
                    "resource": "/datasets/bolivia-science-works/datapackage.yaml",
                    "title": "Contrato Frictionless de publicaciones científicas de Bolivia",
                },
            ],
            "x-odkn": {
                "labels": {
                    "pref_label": {
                        "es": "Cuarentena de homónimos institucionales y falsos positivos",
                        "en": "Institutional homonyms and arXiv false-positive quarantine rule",
                    }
                },
                "relations": [
                    {"predicate": "skos:related", "path": "/rules/cuarentena-homonimo-unandes.md"},
                    {"predicate": "skos:related", "path": "/datasets/bolivia-institution-audit.md"},
                    {"predicate": "skos:related", "path": "/datasets/bolivia-institutions.md"},
                    {"predicate": "skos:related", "path": "/crosswalks/ciencia-instituciones-a-ror.md"},
                ],
            },
        },
        """# Regla de cuarentena de homónimos institucionales y falsos positivos de arXiv

## Alcance

Esta regla generaliza [cuarentena-homonimo-unandes](./cuarentena-homonimo-unandes.md) y respalda las 8 entradas `1:0` por homonimia en [ciencia-instituciones-a-ror](../crosswalks/ciencia-instituciones-a-ror.md)[^cw-ror-dp], documentadas íntegramente en el dataset [bolivia-institution-audit](../datasets/bolivia-institution-audit.md)[^audit-dp].

## Homónimos institucionales en cuarentena (8 entidades)

Mediante muestreo de cadenas crudas de afiliación en OpenAlex se aislaron 8 identificadores `BO` con alta contaminación extranjera en `data/processed/quarantine/homonym_institutions.csv`:

- `I120753068` — Universidad La Salle Bolivia (precisión muestral `20.8%`; colisión con `CO;MX;PH`, 5,545 obras crudas).
- `I4210143738` — Universidad de Los Andes Bolivia / UNANDES (precisión `0.0%`; `CO;CL;VE`, 4,105 obras crudas).
- `I4210146931` — Universidad Andina Simón Bolívar / UASB (precisión `0.0%`; `EC;BR`, 3,148 obras crudas).
- `I4210107451` — Universidad Loyola (precisión `13.3%`; `ES;CO`, 205 obras crudas).
- `I4210108197` — Universidad Central / UNICEN (precisión `13.3%`; `AR;CO;CU;CL`, 168 obras crudas).
- `I4210149083` — Universidad Unidad (precisión `0.0%`; `ES;AR;CO;IL`, 52 obras crudas).
- `I4210133381` — Universidad Latinoamericana / ULAT (precisión `20.0%`; `MX;PE`, 42 obras crudas).
- `I4210123397` — Plan International Bolivia (precisión `6.7%`; `GB;US;AU;KE;CO;TZ;UG`, 36 obras crudas).

## Obras en cuarentena (24 registros auditables)

1. **Obras homónimas institucionales (16)**: 12 registros de UNANDES y 4 registros de UASB Ecuador (`W4400620765`, `W1541057556`, `W7236861384`, `W7236814513`) preservados en `data/processed/quarantine/homonym_works.csv`.
2. **Falsos positivos de arXiv (8)**: 8 preimpresiones capturadas por `all:Bolivia` pertenecientes a la investigadora `Bolivia Cuevas-Otahola` sin afiliación boliviana, aisladas en `data/processed/quarantine/false_positive_arxiv_works.csv` antes de conformar las 505 publicaciones verificadas de `bolivia_works`[^works-dp-hom].""",
    )

    _write_frontmatter_md(
        KNOWLEDGE_DIR / "rules" / "cobertura-territorial-nacional.md",
        {
            "type": "Rule",
            "title": "Regla de cobertura territorial nacional y cuarentena 1:0",
            "description": "Define el tratamiento obligatorio de registros con etiqueta nacional 'Bolivia' como correspondencia 1:0 y la cobertura integral de los 9 departamentos INE-DPA (01-09) en instituciones y publicaciones.",
            "tags": ["rule", "ine-dpa", "territorio", "data-quality", "TLP:CLEAR"],
            "status": "draft",
            "generated": {"by": AGENT_BY, "at": GENERATED_AT},
            "sources": [
                {
                    "id": "bolivia-works-dp",
                    "resource": "/datasets/bolivia-science-works/datapackage.yaml",
                    "title": "Contrato Frictionless de publicaciones científicas de Bolivia",
                },
                {
                    "id": "bolivia-inst-dp",
                    "resource": "/datasets/bolivia-institutions/datapackage.yaml",
                    "title": "Contrato Frictionless de instituciones científicas de Bolivia",
                },
            ],
            "x-odkn": {
                "labels": {
                    "pref_label": {
                        "es": "Cobertura territorial nacional (1:0)",
                        "en": "National territorial coverage and 1:0 quarantine rule",
                    }
                },
                "relations": [
                    {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                    {"predicate": "dct:conformsTo", "ref": "ine-dpa:departamentos"},
                    {"predicate": "skos:related", "path": "/crosswalks/ciencia-departamentos-a-ine-dpa.md"},
                ],
            },
        },
        """# Regla de cobertura territorial nacional y cuarentena `1:0`

## Alcance

Esta regla gobierna la vinculación departamental de los datasets `bolivia_works`[^bolivia-works-dp], `bolivia_institutions`[^bolivia-inst-dp] y las matrices territoriales derivadas frente a los códigos oficiales INE-DPA (`01` a `09`).

## Reglas normativas

1. **Atribución departamental verificada y preservación `1:0`**: En `bolivia_works` (505 publicaciones verificadas), 341 obras reciben código departamental `01`–`09` de forma determinista mediante su institución principal verificada (`primary_institution_id` -> `bolivia_institutions.codigo_ine_dep`), mientras que las 164 obras con afiliación nacional o sin sede departamental mapeada conservan `department = "Bolivia"` y `codigo_ine_dep = ""`. Nunca deben forzarse a un departamento ni descartarse con `INNER JOIN`; deben resolverse vía la entrada `1:0` de [ciencia-departamentos-a-ine-dpa](../crosswalks/ciencia-departamentos-a-ine-dpa.md) con `LEFT JOIN`.
2. **Cobertura territorial completa (9/9 departamentos)**: El directorio auditado de 47 instituciones verificadas (`bolivia_institutions`) y la matriz `bolivia_dept_disciplines` cubren los 9 departamentos oficiales de la [clasificación departamental](../classifications/bolivia-departments.md), incluyendo `Tarija` (`06`) y `Pando` (`09`).
3. **Preservación de ceros a la izquierda**: Toda lectura SQL/DuckDB de códigos INE-DPA (`01`..`09`) debe preservar el tipo texto (`all_varchar=true` o `VARCHAR`) para evitar la pérdida del cero inicial.""",
    )

    _write_frontmatter_md(
        KNOWLEDGE_DIR / "rules" / "deduplicacion-federada.md",
        {
            "type": "Rule",
            "title": "Regla de deduplicación federada de publicaciones",
            "description": "Establece la prioridad determinista de identificadores persistentes (DOI normalizado, arXiv ID, PMID y OpenAlex ID) para fusionar registros provenientes de múltiples servicios bibliográficos.",
            "tags": ["rule", "deduplication", "provenance", "data-quality", "TLP:CLEAR"],
            "status": "draft",
            "generated": {"by": AGENT_BY, "at": GENERATED_AT},
            "sources": [
                {
                    "id": "federated-openapi",
                    "resource": "/services/federated-search/openapi.yaml",
                    "title": "Contrato OpenAPI del servicio de búsqueda federada",
                },
                {
                    "id": "openalex-openapi",
                    "resource": "/services/openalex/openapi.yaml",
                    "title": "Contrato OpenAPI de OpenAlex",
                },
            ],
            "x-odkn": {
                "labels": {
                    "pref_label": {
                        "es": "Deduplicación federada de publicaciones",
                        "en": "Federated scholarly publication deduplication rule",
                    }
                },
                "relations": [
                    {"predicate": "skos:related", "path": "/concepts/scientific-publication.md"},
                    {"predicate": "skos:related", "path": "/datasets/bolivia-science-works.md"},
                    {"predicate": "skos:related", "path": "/rules/corroboracion-multifuente.md"},
                ],
            },
        },
        """# Regla de deduplicación federada de publicaciones

## Criterio determinista

Cuando el motor de búsqueda federada[^federated-openapi] integra resultados de OpenAlex[^openalex-openapi], Crossref, Europe PMC, SciELO Bolivia, arXiv, Semantic Scholar y ORCID:

1. **Clave primaria de fusión**: Se normaliza el DOI en minúsculas sin prefijo `https://doi.org/` ni sufijos de versión transitorios.
2. **Claves secundarias**: En ausencia de DOI se emplea `arxiv_id` normalizado (sin sufijo de versión), luego `pmid` y finalmente el par `(título normalizado, año)`.
3. **Cero descartes silenciosos**: Las columnas `sources`, `corroborated_sources` y `sources_count` preservan todas las fuentes que confirmaron la obra conforme a la [regla de corroboración multifuente](./corroboracion-multifuente.md).""",
    )

    _write_frontmatter_md(
        KNOWLEDGE_DIR / "rules" / "corroboracion-multifuente.md",
        {
            "type": "Rule",
            "title": "Regla de corroboración multifuente de publicaciones",
            "description": "Define los criterios de cruce y confirmación de publicaciones bolivianas entre OpenAlex, Crossref, Europe PMC, SciELO Bolivia, arXiv, Semantic Scholar y ORCID sin descartes silenciosos.",
            "tags": ["rule", "corroboration", "provenance", "multisource", "TLP:CLEAR"],
            "status": "draft",
            "generated": {"by": AGENT_BY, "at": GENERATED_AT},
            "sources": [
                {
                    "id": "source-cov-dp",
                    "resource": "/datasets/bolivia-source-coverage/datapackage.yaml",
                    "title": "Contrato Frictionless de cobertura por fuente bibliográfica",
                },
                {
                    "id": "bib-sources-dp",
                    "resource": "/classifications/bibliographic-sources/datapackage.yaml",
                    "title": "Contrato Frictionless de la clasificación de fuentes bibliográficas",
                },
                {
                    "id": "works-dp-corr",
                    "resource": "/datasets/bolivia-science-works/datapackage.yaml",
                    "title": "Contrato Frictionless de publicaciones científicas de Bolivia",
                },
            ],
            "x-odkn": {
                "labels": {
                    "pref_label": {
                        "es": "Corroboración multifuente",
                        "en": "Multi-source scholarly corroboration rule",
                    }
                },
                "relations": [
                    {"predicate": "skos:related", "path": "/datasets/bolivia-source-coverage.md"},
                    {"predicate": "skos:related", "path": "/classifications/bibliographic-sources.md"},
                    {"predicate": "skos:related", "path": "/variables/corroboration-count.md"},
                    {"predicate": "skos:related", "path": "/rules/deduplicacion-federada.md"},
                ],
            },
        },
        """# Regla de corroboración multifuente de publicaciones

## Principio de verificación cruzada

Cada obra verificada de `bolivia_works`[^works-dp-corr] se contrasta contra los siete catálogos controlados en [bibliographic-sources](../classifications/bibliographic-sources.md)[^bib-sources-dp] y sintetizados en [bolivia-source-coverage](../datasets/bolivia-source-coverage.md)[^source-cov-dp]:

1. **Conteo de corroboración (`sources_count`)**: Registra el número de fuentes independientes (`>= 1`) que confirman el mismo registro por identificador persistente (DOI, arXiv ID, PMID/PMCID) o coincidencia normalizada. En el corte actual, **340 de 505 obras (`67.33%`)** están corroboradas por `>= 2` fuentes.
2. **Fuentes regionales y de preimpresión**: Las obras exclusivas de SciELO Bolivia (`is_scielo_bolivia = true`, 86 artículos 100% acceso abierto diamante) o arXiv (51 preimpresiones limpias) se preservan íntegras aun cuando `sources_count = 1`, reflejando la cobertura regional fuera de índices globales.
3. **Enriquecimiento ORCID y financiadores**: Los campos `orcid_count`, `pmcid`, `funder_names` y `license` se consolidan desde ORCID, Crossref, Europe PMC y OpenAlex sin sobrescribir evidencia verificada.""",
    )

    _write_frontmatter_md(
        KNOWLEDGE_DIR / "rules" / "afiliacion-institucional-no-mapeada.md",
        {
            "type": "Rule",
            "title": "Regla de afiliación institucional no mapeada (1:0)",
            "description": "Define el manejo explícito 1:0 para obras bolivianas cuya afiliación institucional no cuenta con identificador OpenAlex/ROR verificado en el crosswalk institucional.",
            "tags": ["rule", "ror", "institutions", "data-quality", "TLP:CLEAR"],
            "status": "draft",
            "generated": {"by": AGENT_BY, "at": GENERATED_AT},
            "sources": [
                {
                    "id": "cw-ror-unmapped",
                    "resource": "/crosswalks/ciencia-instituciones-a-ror/datapackage.yaml",
                    "title": "Contrato Frictionless del crosswalk instituciones a ROR",
                },
                {
                    "id": "works-dp-unmapped",
                    "resource": "/datasets/bolivia-science-works/datapackage.yaml",
                    "title": "Contrato Frictionless de publicaciones científicas de Bolivia",
                },
            ],
            "x-odkn": {
                "labels": {
                    "pref_label": {
                        "es": "Afiliación institucional no mapeada (1:0)",
                        "en": "Unmapped institutional affiliation 1:0 rule",
                    }
                },
                "relations": [
                    {"predicate": "skos:related", "path": "/crosswalks/ciencia-instituciones-a-ror.md"},
                    {"predicate": "skos:related", "path": "/datasets/bolivia-science-works.md"},
                    {"predicate": "skos:related", "path": "/variables/ror-id.md"},
                ],
            },
        },
        """# Regla de afiliación institucional no mapeada (`1:0`)

## Alcance

Respalda la fila explícita `source_code = "UNMAPPED"` (`cardinality = 1:0`, `target_code = ""`) del crosswalk [ciencia-instituciones-a-ror](../crosswalks/ciencia-instituciones-a-ror.md)[^cw-ror-unmapped].

## Reglas normativas

1. **Prohibición de asignación sintética**: Cuando una publicación de `bolivia_works`[^works-dp-unmapped] proviene de fuentes sin identificador institucional persistente (por ejemplo, artículos regionales o preimpresiones con afiliación libre) o corresponde a una entidad fuera del directorio ROR verificado, `primary_institution_id` y `primary_ror_id` deben permanecer vacíos (`""`).
2. **Preservación en uniones analíticas**: Todo cruce contra `bolivia_institutions` o `ciencia_instituciones_a_ror` debe utilizar `LEFT JOIN` para no descartar silenciosamente obras válidas del corpus nacional.""",
    )

    _write_frontmatter_md(
        KNOWLEDGE_DIR / "rules" / "clasificacion-disciplinar-abierta.md",
        {
            "type": "Rule",
            "title": "Regla de clasificación disciplinar abierta (1:0)",
            "description": "Define el manejo explícito 1:0 para publicaciones aún no asignadas a uno de los 26 campos científicos de OpenAlex dentro del crosswalk disciplinar.",
            "tags": ["rule", "disciplines", "openalex", "data-quality", "TLP:CLEAR"],
            "status": "draft",
            "generated": {"by": AGENT_BY, "at": GENERATED_AT},
            "sources": [
                {
                    "id": "cw-disc-dp",
                    "resource": "/crosswalks/ciencia-disciplinas-a-openalex/datapackage.yaml",
                    "title": "Contrato Frictionless del crosswalk disciplinas a OpenAlex",
                },
                {
                    "id": "cls-fields-dp",
                    "resource": "/classifications/scientific-fields/datapackage.yaml",
                    "title": "Contrato Frictionless de la clasificación de campos científicos",
                },
            ],
            "x-odkn": {
                "labels": {
                    "pref_label": {
                        "es": "Clasificación disciplinar abierta (1:0)",
                        "en": "Open disciplinary classification 1:0 rule",
                    }
                },
                "relations": [
                    {"predicate": "skos:related", "path": "/crosswalks/ciencia-disciplinas-a-openalex.md"},
                    {"predicate": "skos:related", "path": "/classifications/scientific-fields.md"},
                    {"predicate": "skos:related", "path": "/variables/scientific-field.md"},
                ],
            },
        },
        """# Regla de clasificación disciplinar abierta (`1:0`)

## Alcance

Respalda la entrada explícita `source_code = "Unclassified"` (`cardinality = 1:0`, `target_code = ""`) del crosswalk [ciencia-disciplinas-a-openalex](../crosswalks/ciencia-disciplinas-a-openalex.md)[^cw-disc-dp] frente a los 26 campos oficiales de [scientific-fields](../classifications/scientific-fields.md)[^cls-fields-dp].

## Reglas normativas

1. **Cero imputación arbitraria**: Las publicaciones cosechadas desde SciELO Bolivia, arXiv o Crossref que todavía no poseen un campo OpenAlex asignado conservan `field_id = ""` o la etiqueta explícita `Unclassified` hasta contar con clasificación verificable.
2. **Integridad en agregaciones**: Los cruces entre `bolivia_works` y `scientific_fields` deben emplear `LEFT JOIN` para contabilizar explícitamente las obras sin clasificación disciplinar.""",
    )

    # 4. Skills (1, executor runbook for DuckDB computations, status: draft)
    _write_lf(
        KNOWLEDGE_DIR / "skills" / "index.md",
        """# Guías de ejecución

- [Ejecución reproducible en DuckDB](./run-duckdb.md)""",
    )
    _write_frontmatter_md(
        KNOWLEDGE_DIR / "skills" / "run-duckdb.md",
        {
            "type": "Skill",
            "title": "Ejecución reproducible de cómputos en DuckDB",
            "description": "Procedimiento estándar offline para cargar las tablas CSV/Parquet del paquete en DuckDB en memoria, ejecutar los SQL sancionados y producir recibos verificables por el attester.",
            "tags": ["skill", "duckdb", "reproducibility", "TLP:CLEAR"],
            "status": "draft",
            "generated": {"by": AGENT_BY, "at": GENERATED_AT},
            "sources": [
                {
                    "id": "sql-attester",
                    "resource": "/attesters/sql_equality.py",
                    "title": "Atestiguador determinista de igualdad SQL",
                }
            ],
            "x-odkn": {
                "labels": {
                    "pref_label": {
                        "es": "Ejecución en DuckDB",
                        "en": "DuckDB reproducible computation runbook",
                    }
                },
                "relations": [
                    {"predicate": "skos:related", "path": "/computations/annual-production-bo.md"},
                    {"predicate": "skos:related", "path": "/computations/dept-discipline-matrix-bo.md"},
                    {"predicate": "skos:related", "path": "/rules/cobertura-territorial-nacional.md"},
                ],
            },
        },
        """# Ejecución reproducible de cómputos en DuckDB

## Procedimiento

1. Abrir una conexión DuckDB aislada en memoria (`:memory:`).
2. Cargar las distribuciones locales de `datasets/<slug>/bolivia_*.parquet` (o `.csv`), así como `classifications/<slug>/*.csv` y `crosswalks/<slug>/*.csv`, empleando `all_varchar=true` al leer clasificaciones o crosswalks con códigos de cero inicial (`01`..`09`).
3. Deshabilitar acceso externo (`SET enable_external_access = false`) antes de ejecutar la consulta sancionada.
4. Capturar el recibo (`executed_sql`, `row_count`, `columns`) y validarlo con `/attesters/sql_equality.py`[^sql-attester].""",
    )

    # 5. Attesters
    _write_lf(
        KNOWLEDGE_DIR / "attesters" / "index.md",
        """# Atestiguadores deterministas

- `sql_equality.py`: verificador determinista de igualdad canónica SQL y recibos de ejecución DuckDB para los cómputos en `../computations/`.""",
    )
    (KNOWLEDGE_DIR / "attesters" / "sql_equality.py").write_bytes(attester_code)

    # 6. Datasets (10 self-contained datasets: 5 existing stable + 5 new cross-dimensional draft)
    datasets_spec: list[tuple[Any, ...]] = [
        (
            "bolivia-annual",
            "bolivia_annual",
            "stable",
            "process:bolivia-science-harvester",
            HARVEST_AT,
            "Serie anual de producción científica de Bolivia (2010–2026)",
            "Serie temporal anual homonym-free con 19,975 publicaciones verificadas (2010–2026), 80.42% de acceso abierto, 360,141 citas y 48.54% de colaboración internacional.",
            ["bolivia", "annual", "time-series", "open-science", "TLP:CLEAR"],
            {"pref_label": {"es": "Serie anual científica de Bolivia", "en": "Bolivia annual scientific production"}},
            {"start": "2010-01-01", "end": "2026-12-31", "accrual_periodicity": "P1W"},
            [
                {"relation": "prov:wasGeneratedBy", "ref": "https://github.com/andres-chirinos/ciencia/blob/main/scripts/build_processed_data.py", "engine": "python", "job": "build_processed_data"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/openalex.md"},
            ],
            [
                {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                {"predicate": "dcat:theme", "path": "/concepts/scientific-publication.md"},
                {"predicate": "dcat:theme", "path": "/concepts/open-access.md"},
                {"predicate": "skos:relatedMatch", "ref": "wd:Q750"},
            ],
            """# Serie anual de producción científica de Bolivia (2010–2026)

Serie agregada anual del sistema científico boliviano entre 2010 y 2026 (17 filas; 19,975 obras limpias, 80.42% en acceso abierto, 48.54% de colaboración internacional y 360,141 citas acumuladas), respaldada por su contrato Frictionless[^dp-bolivia-annual]. Sirve de fuente directa para el cómputo atestiguado de [producción anual](../computations/annual-production-bo.md) y los [indicadores clave](../metrics/bolivia-science-kpis.md).

- Variables asociadas: [`oa_rate`](../variables/oa-rate.md), [`intl_collab_rate`](../variables/intl-collab-rate.md)""",
        ),
        (
            "bolivia-science-works",
            "bolivia_works",
            "stable",
            "process:bolivia-science-harvester",
            HARVEST_AT,
            "Corpus de publicaciones científicas de Bolivia (1996–2026)",
            "Registro bibliográfico enriquecido (38 columnas) de 505 publicaciones científicas bolivianas verificadas con 67.33% de corroboración multifuente (340/505), 341 obras con atribución departamental 9/9 y 164 en cobertura nacional explícita 1:0.",
            ["bolivia", "publications", "open-access", "bibliography", "multisource", "TLP:CLEAR"],
            {"pref_label": {"es": "Publicaciones científicas de Bolivia", "en": "Bolivia scholarly publications corpus"}},
            {"start": "1996-01-01", "end": "2026-12-23", "accrual_periodicity": "P1W"},
            [
                {"relation": "prov:wasGeneratedBy", "ref": "https://github.com/andres-chirinos/ciencia/blob/main/scripts/enrich_multisource_bolivia.py", "engine": "python", "job": "enrich_multisource_bolivia"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/openalex.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/crossref.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/europepmc.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/scielo.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/arxiv.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/semantic-scholar.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/orcid.md"},
            ],
            [
                {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                {"predicate": "dcat:theme", "path": "/concepts/scientific-publication.md"},
                {"predicate": "dcat:theme", "path": "/concepts/open-access.md"},
                {"predicate": "skos:related", "path": "/rules/cobertura-territorial-nacional.md"},
                {"predicate": "skos:related", "path": "/rules/cuarentena-homonimos-institucionales.md"},
                {"predicate": "skos:related", "path": "/rules/corroboracion-multifuente.md"},
                {"predicate": "skos:related", "path": "/rules/deduplicacion-federada.md"},
                {"predicate": "skos:relatedMatch", "ref": "wd:Q591041"},
            ],
            """# Corpus de publicaciones científicas de Bolivia (1996–2026)

Base curada de 505 publicaciones verificadas (38 columnas) documentada mediante contrato Frictionless[^dp-bolivia-science-works], integrando OpenAlex, Crossref, Europe PMC, SciELO Bolivia (86 artículos diamante), arXiv (51 preimpresiones limpias), Semantic Scholar y ORCID (**340/505 = 67.33%** corroboradas en múltiples fuentes).

- **Cobertura territorial**: 341 publicaciones atribuidas a los 9 departamentos INE-DPA (`01`–`09`) y 164 registros con etiqueta nacional `"Bolivia"` tratados explícitamente como `1:0` según [cobertura-territorial-nacional](../rules/cobertura-territorial-nacional.md).
- **Cuarentena auditable**: 16 obras homónimas institucionales y 8 falsos positivos de arXiv aislados conforme a [cuarentena-homonimos-institucionales](../rules/cuarentena-homonimos-institucionales.md).
- **Variables asociadas**: [`oa_status`](../variables/oa-status.md), [`work_type`](../variables/work-type.md), [`cited_by_count`](../variables/cited-by-count.md), [`corroboration_count`](../variables/corroboration-count.md), [`codigo_ine_dep`](../variables/codigo-ine-dep.md), [`scientific_field`](../variables/scientific-field.md).""",
        ),
        (
            "bolivia-institutions",
            "bolivia_institutions",
            "stable",
            "process:bolivia-science-harvester",
            HARVEST_AT,
            "Directorio y desempeño de instituciones científicas de Bolivia",
            "Indicadores bibliométricos observados de 47 universidades, centros y entidades bolivianas verificadas con cobertura integral 9/9 departamentos INE-DPA, ROR, 24,132 perfiles ORCID y tasas reales de acceso abierto y colaboración.",
            ["bolivia", "institutions", "universities", "ror", "orcid", "TLP:CLEAR"],
            {"pref_label": {"es": "Instituciones científicas de Bolivia", "en": "Bolivia research institutions"}},
            {"start": "2010-01-01", "end": "2026-12-25", "accrual_periodicity": "P1W"},
            [
                {"relation": "prov:wasGeneratedBy", "ref": "https://github.com/andres-chirinos/ciencia/blob/main/scripts/build_processed_data.py", "engine": "python", "job": "build_processed_data"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/openalex.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/orcid.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/scielo.md"},
            ],
            [
                {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                {"predicate": "dcat:theme", "path": "/concepts/research-institution.md"},
                {"predicate": "skos:related", "path": "/crosswalks/ciencia-departamentos-a-ine-dpa.md"},
                {"predicate": "skos:related", "path": "/crosswalks/ciencia-instituciones-a-ror.md"},
                {"predicate": "skos:related", "path": "/rules/cuarentena-homonimos-institucionales.md"},
                {"predicate": "skos:relatedMatch", "ref": "wd:Q31855"},
            ],
            """# Directorio y desempeño de instituciones científicas de Bolivia

Cubre **47 instituciones bolivianas verificadas** con presencia en los **9/9 departamentos INE-DPA (`01`–`09`)**, incluyendo Tarija (`06`) y Pando (`09`), respaldadas por su contrato Frictionless[^dp-bolivia-institutions]. La exclusión auditable de 8 homónimos institucionales consta en [bolivia-institution-audit](./bolivia-institution-audit.md) y [cuarentena-homonimos-institucionales](../rules/cuarentena-homonimos-institucionales.md).

- Variables asociadas: [`codigo_ine_dep`](../variables/codigo-ine-dep.md), [`department`](../variables/department.md), [`ror_id`](../variables/ror-id.md), [`institution_type`](../variables/institution-type.md), [`h_index_est`](../variables/h-index-est.md)""",
        ),
        (
            "bolivia-collaborations",
            "bolivia_collaborations",
            "stable",
            "process:bolivia-science-harvester",
            HARVEST_AT,
            "Red de colaboración científica internacional de Bolivia",
            "Principales 25 países socios limpios en coautorías científicas con instituciones bolivianas, desagregados por código macro-regional, volumen compartido, acceso abierto, citas reales y disciplina principal.",
            ["bolivia", "collaboration", "international", "coauthorship", "TLP:CLEAR"],
            {"pref_label": {"es": "Colaboración internacional de Bolivia", "en": "Bolivia international scientific collaborations"}},
            {"start": "2010-01-01", "end": "2026-12-25", "accrual_periodicity": "P1W"},
            [
                {"relation": "prov:wasGeneratedBy", "ref": "https://github.com/andres-chirinos/ciencia/blob/main/scripts/build_processed_data.py", "engine": "python", "job": "build_processed_data"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/openalex.md"},
            ],
            [
                {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                {"predicate": "dcat:theme", "path": "/concepts/scientific-publication.md"},
                {"predicate": "skos:related", "path": "/classifications/partner-regions.md"},
                {"predicate": "skos:relatedMatch", "ref": "wd:Q750"},
            ],
            """# Red de colaboración científica internacional de Bolivia

Resume los **25 países socios** con mayor número de publicaciones conjuntas libres de contaminación homónima con afiliaciones bolivianas, armonizados por `region_code` frente a [partner-regions](../classifications/partner-regions.md) y descritos por su contrato Frictionless[^dp-bolivia-collaborations]. Alimenta el cómputo atestiguado de [colaboración internacional](../computations/international-collab-bo.md).""",
        ),
        (
            "bolivia-topics",
            "bolivia_topics",
            "stable",
            "process:bolivia-science-harvester",
            HARVEST_AT,
            "Disciplinas y áreas temáticas de la ciencia en Bolivia",
            "Distribución homonym-free de las 18 principales áreas científicas de la producción boliviana con volumen de obras, tasa real de acceso abierto, impacto por citas y crecimiento observado 2015–2025.",
            ["bolivia", "topics", "disciplines", "bibliometrics", "TLP:CLEAR"],
            {"pref_label": {"es": "Disciplinas científicas de Bolivia", "en": "Bolivia scientific disciplines"}},
            {"start": "2010-01-01", "end": "2026-12-25", "accrual_periodicity": "P1W"},
            [
                {"relation": "prov:wasGeneratedBy", "ref": "https://github.com/andres-chirinos/ciencia/blob/main/scripts/build_processed_data.py", "engine": "python", "job": "build_processed_data"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/openalex.md"},
            ],
            [
                {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                {"predicate": "dcat:theme", "path": "/concepts/scientific-publication.md"},
                {"predicate": "skos:related", "path": "/classifications/scientific-fields.md"},
                {"predicate": "skos:related", "path": "/crosswalks/ciencia-disciplinas-a-openalex.md"},
                {"predicate": "skos:relatedMatch", "ref": "wd:Q11862829"},
            ],
            """# Disciplinas y áreas temáticas de la ciencia en Bolivia

Consolida las **18 áreas científicas** principales de la producción boliviana libre de homónimos bajo contrato Frictionless[^dp-bolivia-topics], enlazadas por `topic_id` a [scientific-fields](../classifications/scientific-fields.md) y al crosswalk [ciencia-disciplinas-a-openalex](../crosswalks/ciencia-disciplinas-a-openalex.md).

- Variable asociada: [`scientific_field`](../variables/scientific-field.md)""",
        ),
        (
            "bolivia-dept-disciplines",
            "bolivia_dept_disciplines",
            "draft",
            AGENT_BY,
            GENERATED_AT,
            "Matriz departamental de especialización disciplinaria de Bolivia",
            "Cruce territorial por departamento INE-DPA (9/9 departamentos) y campo científico OpenAlex (118 filas) con volumen, acceso abierto, citas, instituciones activas e índice de Ventaja Comparativa Revelada (RCA).",
            ["bolivia", "departments", "disciplines", "rca", "ine-dpa", "TLP:CLEAR"],
            {"pref_label": {"es": "Especialización disciplinaria por departamento", "en": "Bolivia department by discipline specialization matrix"}},
            {"start": "2010-01-01", "end": "2026-12-25", "accrual_periodicity": "P1W"},
            [
                {"relation": "prov:wasGeneratedBy", "ref": "https://github.com/andres-chirinos/ciencia/blob/main/scripts/build_processed_data.py", "engine": "python", "job": "build_processed_data"},
                {"relation": "prov:wasDerivedFrom", "path": "/datasets/bolivia-institutions.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/datasets/bolivia-science-works.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/openalex.md"},
            ],
            [
                {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                {"predicate": "dcat:theme", "path": "/concepts/scientific-publication.md"},
                {"predicate": "skos:related", "path": "/classifications/bolivia-departments.md"},
                {"predicate": "skos:related", "path": "/classifications/scientific-fields.md"},
                {"predicate": "skos:related", "path": "/crosswalks/ciencia-departamentos-a-ine-dpa.md"},
                {"predicate": "skos:related", "path": "/variables/rca-specialization.md"},
            ],
            """# Matriz departamental de especialización disciplinaria de Bolivia

Tabla relacional de grano `(codigo_ine_dep, field_id)` con **118 filas** que cubre los **9/9 departamentos INE-DPA (`01`–`09`)** y sus disciplinas científicas activas bajo contrato Frictionless[^dp-bolivia-dept-disciplines]. Permite evaluar especialización territorial relativa mediante [`rca_index`](../variables/rca-specialization.md) y respalda el cómputo [dept-discipline-matrix-bo](../computations/dept-discipline-matrix-bo.md).""",
        ),
        (
            "bolivia-inst-disciplines",
            "bolivia_inst_disciplines",
            "draft",
            AGENT_BY,
            GENERATED_AT,
            "Especialización disciplinaria por institución científica de Bolivia",
            "Desglose de 298 combinaciones institución-disciplina para las instituciones bolivianas verificadas con volumen, acceso abierto, citas y participación relativa interna.",
            ["bolivia", "institutions", "disciplines", "bibliometrics", "TLP:CLEAR"],
            {"pref_label": {"es": "Disciplinas por institución boliviana", "en": "Bolivia institution by discipline breakdown"}},
            {"start": "2010-01-01", "end": "2026-12-25", "accrual_periodicity": "P1W"},
            [
                {"relation": "prov:wasGeneratedBy", "ref": "https://github.com/andres-chirinos/ciencia/blob/main/scripts/build_processed_data.py", "engine": "python", "job": "build_processed_data"},
                {"relation": "prov:wasDerivedFrom", "path": "/datasets/bolivia-institutions.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/openalex.md"},
            ],
            [
                {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                {"predicate": "dcat:theme", "path": "/concepts/research-institution.md"},
                {"predicate": "skos:related", "path": "/classifications/scientific-fields.md"},
                {"predicate": "skos:related", "path": "/classifications/bolivia-departments.md"},
                {"predicate": "skos:related", "path": "/crosswalks/ciencia-departamentos-a-ine-dpa.md"},
            ],
            """# Especialización disciplinaria por institución científica de Bolivia

Tabla relacional de grano `(institution_id, field_id)` con **298 filas** vinculada a [bolivia-institutions](./bolivia-institutions.md) y [scientific-fields](../classifications/scientific-fields.md) mediante su contrato Frictionless[^dp-bolivia-inst-disciplines]. Alimenta el perfil 360° en [institution-profile-bo](../computations/institution-profile-bo.md).""",
        ),
        (
            "bolivia-inst-collaborations",
            "bolivia_inst_collaborations",
            "draft",
            AGENT_BY,
            GENERATED_AT,
            "Colaboración internacional por institución científica de Bolivia",
            "Matriz institución por país socio con 555 vínculos verificados, armonizada con códigos departamentales INE-DPA y regiones partner-regions.",
            ["bolivia", "institutions", "collaboration", "international", "TLP:CLEAR"],
            {"pref_label": {"es": "Colaboración internacional por institución", "en": "Bolivia institution international collaborations"}},
            {"start": "2010-01-01", "end": "2026-12-25", "accrual_periodicity": "P1W"},
            [
                {"relation": "prov:wasGeneratedBy", "ref": "https://github.com/andres-chirinos/ciencia/blob/main/scripts/build_processed_data.py", "engine": "python", "job": "build_processed_data"},
                {"relation": "prov:wasDerivedFrom", "path": "/datasets/bolivia-institutions.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/datasets/bolivia-collaborations.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/openalex.md"},
            ],
            [
                {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                {"predicate": "dcat:theme", "path": "/concepts/research-institution.md"},
                {"predicate": "skos:related", "path": "/classifications/partner-regions.md"},
                {"predicate": "skos:related", "path": "/classifications/bolivia-departments.md"},
                {"predicate": "skos:related", "path": "/crosswalks/ciencia-departamentos-a-ine-dpa.md"},
            ],
            """# Colaboración internacional por institución científica de Bolivia

Tabla relacional de grano `(institution_id, country_code)` con **555 vínculos institucionales** descritos bajo contrato Frictionless[^dp-bolivia-inst-collaborations], cruzando instituciones bolivianas verificadas con países socios y regiones controladas en [partner-regions](../classifications/partner-regions.md). Alimenta [institution-profile-bo](../computations/institution-profile-bo.md).""",
        ),
        (
            "bolivia-source-coverage",
            "bolivia_source_coverage",
            "draft",
            AGENT_BY,
            GENERATED_AT,
            "Cobertura y corroboración por fuente bibliográfica de Bolivia",
            "Resumen cuantitativo de las 7 fuentes bibliográficas integradas (OpenAlex, Crossref, Europe PMC, SciELO Bolivia, arXiv, Semantic Scholar y ORCID) con registros totales, únicos, corroborados, OA, DOI y ORCID.",
            ["bolivia", "sources", "corroboration", "provenance", "multisource", "TLP:CLEAR"],
            {"pref_label": {"es": "Cobertura por fuente bibliográfica", "en": "Bolivia bibliographic source coverage"}},
            {"start": "1996-01-01", "end": "2026-12-25", "accrual_periodicity": "P1W"},
            [
                {"relation": "prov:wasGeneratedBy", "ref": "https://github.com/andres-chirinos/ciencia/blob/main/scripts/build_processed_data.py", "engine": "python", "job": "build_processed_data"},
                {"relation": "prov:wasDerivedFrom", "path": "/datasets/bolivia-science-works.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/openalex.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/crossref.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/europepmc.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/scielo.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/arxiv.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/semantic-scholar.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/orcid.md"},
            ],
            [
                {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                {"predicate": "dcat:theme", "path": "/concepts/scientific-publication.md"},
                {"predicate": "skos:related", "path": "/classifications/bibliographic-sources.md"},
                {"predicate": "skos:related", "path": "/rules/corroboracion-multifuente.md"},
                {"predicate": "skos:related", "path": "/variables/bibliographic-source.md"},
            ],
            """# Cobertura y corroboración por fuente bibliográfica de Bolivia

Consolida las **7 fuentes bibliográficas** del observatorio en un registro de grano `source_code` bajo contrato Frictionless[^dp-bolivia-source-coverage], midiendo cobertura total, exclusividad, tasa de corroboración cruzada, disponibilidad de DOI, perfiles ORCID y acceso abierto conforme a [corroboracion-multifuente](../rules/corroboracion-multifuente.md). Alimenta el cómputo [source-corroboration-bo](../computations/source-corroboration-bo.md).""",
        ),
        (
            "bolivia-institution-audit",
            "bolivia_institution_audit",
            "draft",
            AGENT_BY,
            GENERATED_AT,
            "Auditoría forense de afiliaciones institucionales de Bolivia",
            "Registro auditable de 55 instituciones OpenAlex BO evaluadas (47 verificadas y 8 homónimos en cuarentena) con precisión muestral estimada, países en colisión y referencia normativa.",
            ["bolivia", "institutions", "audit", "quarantine", "data-quality", "TLP:CLEAR"],
            {"pref_label": {"es": "Auditoría forense institucional", "en": "Bolivia institutional disambiguation audit"}},
            {"start": "2010-01-01", "end": "2026-12-25", "accrual_periodicity": "P1W"},
            [
                {"relation": "prov:wasGeneratedBy", "ref": "https://github.com/andres-chirinos/ciencia/blob/main/scripts/build_processed_data.py", "engine": "python", "job": "build_processed_data"},
                {"relation": "prov:wasDerivedFrom", "path": "/datasets/bolivia-institutions.md"},
                {"relation": "prov:wasDerivedFrom", "path": "/services/openalex.md"},
            ],
            [
                {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                {"predicate": "dcat:theme", "path": "/concepts/research-institution.md"},
                {"predicate": "skos:related", "path": "/crosswalks/ciencia-instituciones-a-ror.md"},
                {"predicate": "skos:related", "path": "/crosswalks/ciencia-departamentos-a-ine-dpa.md"},
                {"predicate": "skos:related", "path": "/rules/cuarentena-homonimos-institucionales.md"},
                {"predicate": "skos:related", "path": "/rules/cuarentena-homonimo-unandes.md"},
            ],
            """# Auditoría forense de afiliaciones institucionales de Bolivia

Registra de manera transparente y reproducible las **55 instituciones OpenAlex `BO` auditadas** (**47 `verified`** + **8 `quarantined_homonym`**) bajo contrato Frictionless[^dp-bolivia-institution-audit], consignando precisión muestral estimada, países homónimos en colisión (`homonym_countries`), archivo de cuarentena y enlace normativo a [cuarentena-homonimos-institucionales](../rules/cuarentena-homonimos-institucionales.md).""",
        ),
    ]

    _write_lf(
        KNOWLEDGE_DIR / "datasets" / "index.md",
        """# Conjuntos de datos

- [Serie anual de producción científica de Bolivia (2010–2026)](./bolivia-annual.md)
- [Corpus de publicaciones científicas de Bolivia (1996–2026)](./bolivia-science-works.md)
- [Directorio y desempeño de instituciones científicas de Bolivia](./bolivia-institutions.md)
- [Red de colaboración científica internacional de Bolivia](./bolivia-collaborations.md)
- [Disciplinas y áreas temáticas de la ciencia en Bolivia](./bolivia-topics.md)
- [Matriz departamental de especialización disciplinaria de Bolivia](./bolivia-dept-disciplines.md)
- [Especialización disciplinaria por institución científica de Bolivia](./bolivia-inst-disciplines.md)
- [Colaboración internacional por institución científica de Bolivia](./bolivia-inst-collaborations.md)
- [Cobertura y corroboración por fuente bibliográfica de Bolivia](./bolivia-source-coverage.md)
- [Auditoría forense de afiliaciones institucionales de Bolivia](./bolivia-institution-audit.md)""",
    )

    for (
        slug,
        stem,
        status,
        gen_by,
        gen_at,
        title,
        desc,
        tags,
        labels,
        temporal,
        lineage,
        relations,
        body,
    ) in datasets_spec:
        ds_dir = KNOWLEDGE_DIR / "datasets" / slug
        csv_dst = ds_dir / f"{stem}.csv"
        pq_dst = ds_dir / f"{stem}.parquet"
        _copy_file(PROCESSED_DIR / "datasets" / f"{stem}.csv", csv_dst)
        _copy_file(PROCESSED_DIR / "datasets" / f"{stem}.parquet", pq_dst)

        fields = DATASET_FIELDS[slug]
        _assert_csv_headers_match(csv_dst, fields)

        dp_path = ds_dir / "datapackage.yaml"
        dp_data = _build_datapackage(
            name=slug,
            title=title,
            description=desc,
            csv_filename=f"{stem}.csv",
            parquet_filename=f"{stem}.parquet",
            resource_stem=stem,
            fields=fields,
        )
        _write_yaml(dp_path, dp_data)

        dp_sha = _sha256(dp_path)
        csv_sha = _sha256(csv_dst)
        pq_sha = _sha256(pq_dst)

        _write_frontmatter_md(
            KNOWLEDGE_DIR / "datasets" / f"{slug}.md",
            {
                "type": "Dataset",
                "title": title,
                "description": desc,
                "resource": f"/datasets/{slug}/{stem}.csv",
                "tags": tags,
                "status": status,
                "generated": {"by": gen_by, "at": gen_at},
                "sources": [
                    {
                        "id": f"dp-{slug}",
                        "resource": f"/datasets/{slug}/datapackage.yaml",
                        "title": f"Data Package Frictionless de {title}",
                    }
                ],
                "x-odkn": {
                    "labels": labels,
                    "coverage": {"temporal": temporal, "spatial_bbox": BOLIVIA_BBOX},
                    "metadata": [
                        {
                            "standard": "datapackage/2.0",
                            "path": f"/datasets/{slug}/datapackage.yaml",
                            "sha256": dp_sha,
                            "license": "CC-BY-4.0",
                            "publisher": {"name": "Ciencia Abierta Bolivia"},
                        }
                    ],
                    "contracts": [
                        {
                            "standard": "tableschema/datapackage",
                            "path": f"/datasets/{slug}/datapackage.yaml",
                            "sha256": dp_sha,
                            "format": "yaml",
                        }
                    ],
                    "distributions": [
                        {
                            "path": f"/datasets/{slug}/{stem}.csv",
                            "sha256": csv_sha,
                            "media_type": "text/csv",
                            "format": "csv",
                            "byte_size": csv_dst.stat().st_size,
                        },
                        {
                            "path": f"/datasets/{slug}/{stem}.parquet",
                            "sha256": pq_sha,
                            "media_type": "application/vnd.apache.parquet",
                            "format": "parquet",
                            "byte_size": pq_dst.stat().st_size,
                        },
                    ],
                    "lineage": lineage,
                    "relations": relations,
                },
            },
            body,
        )

        _write_tabular_sidecars("datasets", slug, stem, max_bytes_hint=52428800)

    # 7. Classifications (7, Tier 2 -> status: draft)
    classifications_spec = [
        (
            "bolivia-departments",
            "bolivia_departments",
            "Clasificación de departamentos de Bolivia (INE-DPA 01–09)",
            "Vocabulario controlado de los 9 departamentos oficiales del Estado Plurinacional de Bolivia alineado a los códigos INE-DPA 01–09, incluyendo Tarija (06) y Pando (09).",
            ["classification", "bolivia", "ine-dpa", "departamentos", "TLP:CLEAR"],
            {"pref_label": {"es": "Departamentos de Bolivia (INE-DPA)", "en": "Departments of Bolivia (INE-DPA)"}},
            [
                {"predicate": "dct:conformsTo", "ref": "ine-dpa:departamentos"},
                {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                {"predicate": "skos:related", "path": "/crosswalks/ciencia-departamentos-a-ine-dpa.md"},
                {"predicate": "skos:related", "path": "/variables/codigo-ine-dep.md"},
            ],
            [
                {"name": "code", "type": "string", "title": "Código departamental", "constraints": {"required": True, "unique": True}},
                {"name": "label_es", "type": "string", "title": "Nombre oficial del departamento"},
                {"name": "sigla", "type": "string", "title": "Sigla de tres letras"},
                {"name": "ine_dpa_code", "type": "string", "title": "Código oficial INE-DPA (01-09)"},
                {"name": "valid_from", "type": "date", "title": "Inicio de vigencia"},
                {"name": "valid_to", "type": "string", "title": "Fin de vigencia (vacío si vigente)"},
            ],
            """# Clasificación de departamentos de Bolivia (INE-DPA 01–09)

Incluye la totalidad de los 9 departamentos de Bolivia conforme a la División Político-Administrativa del INE (`01` Chuquisaca a `09` Pando), empaquetada en su contrato Frictionless[^dp-bolivia-departments]. Todos los departamentos —incluyendo `Tarija` (`06`) y `Pando` (`09`)— cuentan ahora con instituciones verificadas en [bolivia-institutions](../datasets/bolivia-institutions.md) y cobertura en [bolivia-dept-disciplines](../datasets/bolivia-dept-disciplines.md).""",
        ),
        (
            "oa-status",
            "oa_status",
            "Clasificación de modalidades de acceso abierto",
            "Vocabulario controlado de los seis estados de acceso abierto utilizados en el corpus científico boliviano (diamante, dorado, verde, híbrido, bronce y cerrado).",
            ["classification", "open-access", "publishing", "TLP:CLEAR"],
            {"pref_label": {"es": "Modalidades de acceso abierto", "en": "Open Access status classification"}},
            [
                {"predicate": "skos:related", "path": "/concepts/open-access.md"},
                {"predicate": "skos:related", "path": "/variables/oa-status.md"},
            ],
            [
                {"name": "code", "type": "string", "title": "Código de estado", "constraints": {"required": True, "unique": True}},
                {"name": "label_es", "type": "string", "title": "Etiqueta en español"},
                {"name": "label_en", "type": "string", "title": "Etiqueta en inglés"},
                {"name": "is_open_access", "type": "boolean", "title": "Indicador booleano de acceso abierto"},
                {"name": "description_es", "type": "string", "title": "Definición editorial"},
                {"name": "valid_from", "type": "date", "title": "Inicio de vigencia"},
                {"name": "valid_to", "type": "string", "title": "Fin de vigencia"},
            ],
            """# Clasificación de modalidades de acceso abierto

Controla los seis códigos de `oa_status` presentes en [bolivia-science-works](../datasets/bolivia-science-works.md) conforme a su contrato Frictionless[^dp-oa-status] y al concepto de [Acceso Abierto](../concepts/open-access.md).""",
        ),
        (
            "institution-type",
            "institution_type",
            "Clasificación de tipos de institución científica",
            "Vocabulario controlado de categorías organizacionales de instituciones bolivianas (universidad, estatal, repositorio y otra) armonizado con ROR y OpenAlex.",
            ["classification", "institution", "ror", "TLP:CLEAR"],
            {"pref_label": {"es": "Tipos de institución", "en": "Research institution types"}},
            [
                {"predicate": "skos:related", "path": "/concepts/research-institution.md"},
                {"predicate": "skos:related", "path": "/variables/institution-type.md"},
            ],
            [
                {"name": "code", "type": "string", "title": "Código de tipo institucional", "constraints": {"required": True, "unique": True}},
                {"name": "label_es", "type": "string", "title": "Etiqueta en español"},
                {"name": "label_en", "type": "string", "title": "Etiqueta en inglés"},
                {"name": "description_es", "type": "string", "title": "Descripción"},
                {"name": "valid_from", "type": "date", "title": "Inicio de vigencia"},
                {"name": "valid_to", "type": "string", "title": "Fin de vigencia"},
            ],
            """# Clasificación de tipos de institución científica

Vocabulario controlado para la columna `institution_type` en [bolivia-institutions](../datasets/bolivia-institutions.md), descrito en su contrato Frictionless[^dp-institution-type].""",
        ),
        (
            "work-type",
            "work_type",
            "Clasificación de tipos de publicación científica",
            "Vocabulario controlado de los 11 tipos documentales presentes en el corpus bibliográfico boliviano (artículo, preimpresión, revisión, libro, ponencia, tesis, entre otros).",
            ["classification", "publication", "work-type", "TLP:CLEAR"],
            {"pref_label": {"es": "Tipos de publicación", "en": "Scholarly work types"}},
            [
                {"predicate": "skos:related", "path": "/concepts/scientific-publication.md"},
                {"predicate": "skos:related", "path": "/variables/work-type.md"},
            ],
            [
                {"name": "code", "type": "string", "title": "Código de tipo documental", "constraints": {"required": True, "unique": True}},
                {"name": "label_es", "type": "string", "title": "Etiqueta en español"},
                {"name": "label_en", "type": "string", "title": "Etiqueta en inglés"},
                {"name": "description_es", "type": "string", "title": "Descripción"},
                {"name": "valid_from", "type": "date", "title": "Inicio de vigencia"},
                {"name": "valid_to", "type": "string", "title": "Fin de vigencia"},
            ],
            """# Clasificación de tipos de publicación científica

Controla los 11 valores documentales de `work_type` observados en [bolivia-science-works](../datasets/bolivia-science-works.md) conforme a su contrato Frictionless[^dp-work-type].""",
        ),
        (
            "bibliographic-sources",
            "bibliographic_sources",
            "Clasificación de fuentes bibliográficas federadas",
            "Vocabulario controlado de las 7 fuentes bibliográficas y registros integrados (OpenAlex, Crossref, Europe PMC, SciELO Bolivia, arXiv, Semantic Scholar y ORCID) vinculados a sus servicios OpenAPI.",
            ["classification", "sources", "bibliometrics", "federated", "TLP:CLEAR"],
            {"pref_label": {"es": "Fuentes bibliográficas", "en": "Federated bibliographic sources"}},
            [
                {"predicate": "skos:related", "path": "/services/openalex.md"},
                {"predicate": "skos:related", "path": "/services/crossref.md"},
                {"predicate": "skos:related", "path": "/services/europepmc.md"},
                {"predicate": "skos:related", "path": "/services/scielo.md"},
                {"predicate": "skos:related", "path": "/services/arxiv.md"},
                {"predicate": "skos:related", "path": "/services/semantic-scholar.md"},
                {"predicate": "skos:related", "path": "/services/orcid.md"},
                {"predicate": "skos:related", "path": "/datasets/bolivia-source-coverage.md"},
                {"predicate": "skos:related", "path": "/variables/bibliographic-source.md"},
                {"predicate": "skos:related", "path": "/rules/corroboracion-multifuente.md"},
            ],
            [
                {"name": "code", "type": "string", "title": "Código canónico de la fuente", "constraints": {"required": True, "unique": True}},
                {"name": "label_es", "type": "string", "title": "Nombre en español"},
                {"name": "label_en", "type": "string", "title": "Nombre en inglés"},
                {"name": "source_role", "type": "string", "title": "Rol funcional de la fuente"},
                {"name": "service_path", "type": "string", "title": "Ruta interna al servicio OpenAPI"},
                {"name": "homepage_ref", "type": "string", "title": "URL oficial de la fuente"},
                {"name": "valid_from", "type": "date", "title": "Inicio de vigencia"},
                {"name": "valid_to", "type": "string", "title": "Fin de vigencia"},
            ],
            """# Clasificación de fuentes bibliográficas federadas

Vocabulario controlado de las **7 fuentes bibliográficas** del observatorio descrito en su contrato Frictionless[^dp-bibliographic-sources], enlazado directamente con cada contrato OpenAPI en `../services/` (`openalex`, `crossref`, `europepmc`, `scielo`, `arxiv`, `semantic-scholar`, `orcid`) y gobernado por la [regla de corroboración multifuente](../rules/corroboracion-multifuente.md).""",
        ),
        (
            "scientific-fields",
            "scientific_fields",
            "Clasificación de campos científicos (OpenAlex 11–36)",
            "Vocabulario controlado de los 26 campos disciplinares amplios de OpenAlex (códigos 11 a 36) con etiquetas bilingües español/inglés, gran dominio y URI de referencia.",
            ["classification", "disciplines", "openalex", "topics", "TLP:CLEAR"],
            {"pref_label": {"es": "Campos científicos (OpenAlex)", "en": "OpenAlex scientific fields"}},
            [
                {"predicate": "dct:conformsTo", "ref": "openalex:fields"},
                {"predicate": "skos:related", "path": "/crosswalks/ciencia-disciplinas-a-openalex.md"},
                {"predicate": "skos:related", "path": "/variables/scientific-field.md"},
                {"predicate": "skos:related", "path": "/datasets/bolivia-topics.md"},
                {"predicate": "skos:related", "path": "/datasets/bolivia-dept-disciplines.md"},
                {"predicate": "skos:related", "path": "/datasets/bolivia-inst-disciplines.md"},
            ],
            [
                {"name": "code", "type": "string", "title": "Código numérico de campo OpenAlex (11-36)", "constraints": {"required": True, "unique": True}},
                {"name": "label_es", "type": "string", "title": "Etiqueta disciplinar en español"},
                {"name": "label_en", "type": "string", "title": "Etiqueta disciplinar en inglés"},
                {"name": "domain_es", "type": "string", "title": "Gran dominio científico en español"},
                {"name": "openalex_ref", "type": "string", "title": "URI canónico del campo en OpenAlex"},
                {"name": "valid_from", "type": "date", "title": "Inicio de vigencia"},
                {"name": "valid_to", "type": "string", "title": "Fin de vigencia"},
            ],
            """# Clasificación de campos científicos (OpenAlex 11–36)

Fuente única de verdad disciplinar con los **26 campos científicos amplios** de OpenAlex descritos en su contrato Frictionless[^dp-scientific-fields]. Armoniza [bolivia-topics](../datasets/bolivia-topics.md), [bolivia-science-works](../datasets/bolivia-science-works.md), [bolivia-dept-disciplines](../datasets/bolivia-dept-disciplines.md) y [bolivia-inst-disciplines](../datasets/bolivia-inst-disciplines.md).""",
        ),
        (
            "partner-regions",
            "partner_regions",
            "Clasificación de regiones geográficas socias (UN M49)",
            "Vocabulario controlado de 6 macro-regiones internacionales (LAC, EUR, NAM, AFR, ASI, OCE) alineado al estándar UN M49 para armonizar redes de coautoría.",
            ["classification", "regions", "collaboration", "un-m49", "TLP:CLEAR"],
            {"pref_label": {"es": "Regiones geográficas socias", "en": "Partner world regions (UN M49)"}},
            [
                {"predicate": "skos:related", "path": "/datasets/bolivia-collaborations.md"},
                {"predicate": "skos:related", "path": "/datasets/bolivia-inst-collaborations.md"},
                {"predicate": "skos:related", "path": "/concepts/bolivia.md"},
            ],
            [
                {"name": "code", "type": "string", "title": "Código macro-regional de tres letras", "constraints": {"required": True, "unique": True}},
                {"name": "label_es", "type": "string", "title": "Nombre de la región en español"},
                {"name": "label_en", "type": "string", "title": "Nombre de la región en inglés"},
                {"name": "un_m49_ref", "type": "string", "title": "Referencia al estándar UN M49"},
                {"name": "valid_from", "type": "date", "title": "Inicio de vigencia"},
                {"name": "valid_to", "type": "string", "title": "Fin de vigencia"},
            ],
            """# Clasificación de regiones geográficas socias (UN M49)

Armoniza los códigos `region_code` (`LAC`, `EUR`, `NAM`, `AFR`, `ASI`, `OCE`) utilizados en [bolivia-collaborations](../datasets/bolivia-collaborations.md) y [bolivia-inst-collaborations](../datasets/bolivia-inst-collaborations.md) bajo contrato Frictionless[^dp-partner-regions].""",
        ),
    ]

    _write_lf(
        KNOWLEDGE_DIR / "classifications" / "index.md",
        """# Clasificaciones controladas

- [Departamentos de Bolivia (INE-DPA 01–09)](./bolivia-departments.md)
- [Modalidades de acceso abierto](./oa-status.md)
- [Tipos de institución científica](./institution-type.md)
- [Tipos de publicación científica](./work-type.md)
- [Fuentes bibliográficas federadas](./bibliographic-sources.md)
- [Campos científicos (OpenAlex 11–36)](./scientific-fields.md)
- [Regiones geográficas socias (UN M49)](./partner-regions.md)""",
    )

    for slug, stem, title, desc, tags, labels, relations, fields, body in classifications_spec:
        c_dir = KNOWLEDGE_DIR / "classifications" / slug
        csv_dst = c_dir / f"{stem}.csv"
        pq_dst = c_dir / f"{stem}.parquet"
        _copy_file(PROCESSED_DIR / "classifications" / f"{stem}.csv", csv_dst)
        _copy_file(PROCESSED_DIR / "classifications" / f"{stem}.parquet", pq_dst)
        _assert_csv_headers_match(csv_dst, fields)

        dp_path = c_dir / "datapackage.yaml"
        _write_yaml(
            dp_path,
            _build_datapackage(
                name=slug,
                title=title,
                description=desc,
                csv_filename=f"{stem}.csv",
                parquet_filename=f"{stem}.parquet",
                resource_stem=stem,
                fields=fields,
            ),
        )
        dp_sha = _sha256(dp_path)
        csv_sha = _sha256(csv_dst)
        pq_sha = _sha256(pq_dst)

        _write_frontmatter_md(
            KNOWLEDGE_DIR / "classifications" / f"{slug}.md",
            {
                "type": "Classification",
                "title": title,
                "description": desc,
                "resource": f"/classifications/{slug}/{stem}.csv",
                "tags": tags,
                "status": "draft",
                "generated": {"by": AGENT_BY, "at": GENERATED_AT},
                "sources": [
                    {
                        "id": f"dp-{slug}",
                        "resource": f"/classifications/{slug}/datapackage.yaml",
                        "title": f"Contrato Frictionless de {title}",
                    }
                ],
                "x-odkn": {
                    "labels": labels,
                    "metadata": [
                        {
                            "standard": "datapackage/2.0",
                            "path": f"/classifications/{slug}/datapackage.yaml",
                            "sha256": dp_sha,
                            "license": "CC-BY-4.0",
                            "publisher": {"name": "Ciencia Abierta Bolivia"},
                        }
                    ],
                    "contracts": [
                        {
                            "standard": "tableschema/datapackage",
                            "path": f"/classifications/{slug}/datapackage.yaml",
                            "sha256": dp_sha,
                            "format": "yaml",
                        }
                    ],
                    "distributions": [
                        {
                            "path": f"/classifications/{slug}/{stem}.csv",
                            "sha256": csv_sha,
                            "media_type": "text/csv",
                            "format": "csv",
                            "byte_size": csv_dst.stat().st_size,
                        },
                        {
                            "path": f"/classifications/{slug}/{stem}.parquet",
                            "sha256": pq_sha,
                            "media_type": "application/vnd.apache.parquet",
                            "format": "parquet",
                            "byte_size": pq_dst.stat().st_size,
                        },
                    ],
                    "relations": relations,
                },
            },
            body,
        )

        _write_tabular_sidecars("classifications", slug, stem, max_bytes_hint=1048576)

    # 8. Crosswalks (3, Tier 2 -> status: draft)
    crosswalks_spec = [
        (
            "ciencia-departamentos-a-ine-dpa",
            "ciencia_departamentos_a_ine_dpa",
            "Crosswalk: Departamentos Ciencia Bolivia -> INE-DPA (01–09)",
            "Correspondencia XKOS determinista (9 entradas 1:1 y 1 entrada 1:0) entre las etiquetas departamentales del observatorio científico y los códigos oficiales INE-DPA 01–09.",
            ["crosswalk", "xkos", "ine-dpa", "departamentos", "TLP:CLEAR"],
            {"pref_label": {"es": "Correspondencia Departamentos -> INE-DPA", "en": "Bolivia departments to INE-DPA crosswalk"}},
            "dp-cw-ine-dpa",
            "Contrato Frictionless del crosswalk departamental INE-DPA",
            [
                {"relation": "prov:used", "path": "/datasets/bolivia-institutions.md"},
                {"relation": "prov:used", "path": "/datasets/bolivia-science-works.md"},
                {"relation": "prov:used", "path": "/datasets/bolivia-dept-disciplines.md"},
                {"relation": "prov:used", "path": "/datasets/bolivia-inst-disciplines.md"},
                {"relation": "prov:used", "path": "/datasets/bolivia-inst-collaborations.md"},
                {"relation": "prov:used", "path": "/datasets/bolivia-institution-audit.md"},
                {"relation": "prov:used", "path": "/classifications/bolivia-departments.md"},
                {"relation": "prov:used", "ref": "ine-dpa:departamentos"},
            ],
            [
                {"predicate": "dct:conformsTo", "ref": "ine-dpa:departamentos"},
                {"predicate": "skos:related", "path": "/rules/cobertura-territorial-nacional.md"},
                {"predicate": "skos:related", "path": "/variables/codigo-ine-dep.md"},
            ],
            """# Crosswalk: Departamentos Ciencia Bolivia -> INE-DPA (01–09)

Formaliza la correspondencia auditable[^dp-cw-ine-dpa] entre las etiquetas territoriales usadas en [instituciones](../datasets/bolivia-institutions.md), [publicaciones](../datasets/bolivia-science-works.md) y las matrices territoriales derivadas frente a los códigos oficiales `01`–`09` de `datos-bo/ine-dpa`.

- **9 entradas `1:1`**: los 9 departamentos oficiales (`Chuquisaca` `01` a `Pando` `09`).
- **1 entrada `1:0`**: el agregado nacional `"Bolivia"` presente en 164 filas de `bolivia_works` sin sede departamental mapeada, referenciando normativamente [cobertura-territorial-nacional](../rules/cobertura-territorial-nacional.md).""",
        ),
        (
            "ciencia-instituciones-a-ror",
            "ciencia_instituciones_a_ror",
            "Crosswalk: Instituciones Ciencia Bolivia -> ROR",
            "Correspondencia XKOS determinista de 56 entradas (47 verificadas 1:1 y 9 entradas 1:0 respaldadas por reglas normativas) entre identificadores institucionales OpenAlex BO y códigos ROR.",
            ["crosswalk", "xkos", "ror", "institutions", "TLP:CLEAR"],
            {"pref_label": {"es": "Correspondencia Instituciones -> ROR", "en": "Bolivia institutions to ROR crosswalk"}},
            "dp-cw-ror",
            "Contrato Frictionless del crosswalk instituciones a ROR",
            [
                {"relation": "prov:used", "path": "/datasets/bolivia-institutions.md"},
                {"relation": "prov:used", "path": "/datasets/bolivia-institution-audit.md"},
                {"relation": "prov:used", "path": "/datasets/bolivia-science-works.md"},
            ],
            [
                {"predicate": "dct:conformsTo", "ref": "https://ror.org/"},
                {"predicate": "skos:related", "path": "/variables/ror-id.md"},
                {"predicate": "skos:related", "path": "/rules/cuarentena-homonimos-institucionales.md"},
                {"predicate": "skos:related", "path": "/rules/afiliacion-institucional-no-mapeada.md"},
            ],
            """# Crosswalk: Instituciones Ciencia Bolivia -> ROR

Formaliza la equivalencia verificada[^dp-cw-ror] de **56 entradas** entre identificadores institucionales OpenAlex del observatorio y el Registro de Organizaciones de Investigación (`ROR`):

- **47 entradas `1:1`**: todas las instituciones bolivianas verificadas en [bolivia-institutions](../datasets/bolivia-institutions.md) con su identificador ROR canónico.
- **8 entradas `1:0` (homónimos en cuarentena)**: las 8 instituciones contaminadas por colisión homónima, enlazadas a [cuarentena-homonimos-institucionales](../rules/cuarentena-homonimos-institucionales.md).
- **1 entrada `1:0` (`UNMAPPED`)**: afiliaciones sin mapeo institucional persistente, enlazada a [afiliacion-institucional-no-mapeada](../rules/afiliacion-institucional-no-mapeada.md).""",
        ),
        (
            "ciencia-disciplinas-a-openalex",
            "ciencia_disciplinas_a_openalex",
            "Crosswalk: Disciplinas Ciencia Bolivia -> OpenAlex Fields",
            "Correspondencia XKOS determinista de 27 entradas (26 campos científicos 1:1 y 1 entrada 1:0 para obras sin clasificación disciplinar) hacia identificadores de campo de OpenAlex.",
            ["crosswalk", "xkos", "openalex", "disciplines", "TLP:CLEAR"],
            {"pref_label": {"es": "Correspondencia Disciplinas -> OpenAlex", "en": "Bolivia scientific disciplines to OpenAlex fields crosswalk"}},
            "dp-cw-openalex-disc",
            "Contrato Frictionless del crosswalk disciplinas a OpenAlex",
            [
                {"relation": "prov:used", "path": "/classifications/scientific-fields.md"},
                {"relation": "prov:used", "path": "/datasets/bolivia-topics.md"},
                {"relation": "prov:used", "path": "/datasets/bolivia-dept-disciplines.md"},
                {"relation": "prov:used", "path": "/datasets/bolivia-inst-disciplines.md"},
                {"relation": "prov:used", "path": "/datasets/bolivia-science-works.md"},
            ],
            [
                {"predicate": "dct:conformsTo", "ref": "openalex:fields"},
                {"predicate": "skos:related", "path": "/variables/scientific-field.md"},
                {"predicate": "skos:related", "path": "/rules/clasificacion-disciplinar-abierta.md"},
            ],
            """# Crosswalk: Disciplinas Ciencia Bolivia -> OpenAlex Fields

Formaliza la correspondencia auditable[^dp-cw-openalex-disc] de **27 entradas** entre los códigos disciplinares del observatorio y la taxonomía abierta de campos científicos de OpenAlex:

- **26 entradas `1:1`**: los 26 campos científicos oficiales (`11` a `36`) definidos en [scientific-fields](../classifications/scientific-fields.md) mapeados hacia `https://openalex.org/fields/<codigo>`.
- **1 entrada `1:0` (`Unclassified`)**: obras aún sin asignación disciplinar en OpenAlex, respaldada normativamente por [clasificacion-disciplinar-abierta](../rules/clasificacion-disciplinar-abierta.md).""",
        ),
    ]

    _write_lf(
        KNOWLEDGE_DIR / "crosswalks" / "index.md",
        """# Correspondencias XKOS

- [Departamentos Ciencia Bolivia -> INE-DPA (01–09)](./ciencia-departamentos-a-ine-dpa.md)
- [Instituciones Ciencia Bolivia -> ROR](./ciencia-instituciones-a-ror.md)
- [Disciplinas Ciencia Bolivia -> OpenAlex Fields](./ciencia-disciplinas-a-openalex.md)""",
    )

    for (
        cw_slug,
        cw_stem,
        title,
        desc,
        tags,
        labels,
        src_id,
        src_title,
        lineage,
        relations,
        body,
    ) in crosswalks_spec:
        cw_dir = KNOWLEDGE_DIR / "crosswalks" / cw_slug
        cw_csv = cw_dir / f"{cw_stem}.csv"
        cw_pq = cw_dir / f"{cw_stem}.parquet"
        _copy_file(PROCESSED_DIR / "crosswalks" / f"{cw_stem}.csv", cw_csv)
        _copy_file(PROCESSED_DIR / "crosswalks" / f"{cw_stem}.parquet", cw_pq)
        _assert_csv_headers_match(cw_csv, CROSSWALK_FIELDS)

        cw_dp = cw_dir / "datapackage.yaml"
        _write_yaml(
            cw_dp,
            _build_datapackage(
                name=cw_slug,
                title=title,
                description=desc,
                csv_filename=f"{cw_stem}.csv",
                parquet_filename=f"{cw_stem}.parquet",
                resource_stem=cw_stem,
                fields=CROSSWALK_FIELDS,
            ),
        )
        dp_sha = _sha256(cw_dp)
        csv_sha = _sha256(cw_csv)
        pq_sha = _sha256(cw_pq)

        _write_frontmatter_md(
            KNOWLEDGE_DIR / "crosswalks" / f"{cw_slug}.md",
            {
                "type": "Crosswalk",
                "title": title,
                "description": desc,
                "resource": f"/crosswalks/{cw_slug}/{cw_stem}.csv",
                "tags": tags,
                "status": "draft",
                "generated": {"by": AGENT_BY, "at": GENERATED_AT},
                "sources": [
                    {
                        "id": src_id,
                        "resource": f"/crosswalks/{cw_slug}/datapackage.yaml",
                        "title": src_title,
                    }
                ],
                "x-odkn": {
                    "labels": labels,
                    "metadata": [
                        {
                            "standard": "datapackage/2.0",
                            "path": f"/crosswalks/{cw_slug}/datapackage.yaml",
                            "sha256": dp_sha,
                            "license": "CC-BY-4.0",
                            "publisher": {"name": "Ciencia Abierta Bolivia"},
                        }
                    ],
                    "contracts": [
                        {
                            "standard": "tableschema/datapackage",
                            "path": f"/crosswalks/{cw_slug}/datapackage.yaml",
                            "sha256": dp_sha,
                            "format": "yaml",
                        }
                    ],
                    "distributions": [
                        {
                            "path": f"/crosswalks/{cw_slug}/{cw_stem}.csv",
                            "sha256": csv_sha,
                            "media_type": "text/csv",
                            "format": "csv",
                            "byte_size": cw_csv.stat().st_size,
                        },
                        {
                            "path": f"/crosswalks/{cw_slug}/{cw_stem}.parquet",
                            "sha256": pq_sha,
                            "media_type": "application/vnd.apache.parquet",
                            "format": "parquet",
                            "byte_size": cw_pq.stat().st_size,
                        },
                    ],
                    "lineage": lineage,
                    "relations": relations,
                },
            },
            body,
        )

        _write_tabular_sidecars("crosswalks", cw_slug, cw_stem, max_bytes_hint=1048576)

    # 9. Services (8 API endpoints)
    services_spec = [
        ("openalex", "Servicio API OpenAlex", "Conector OpenAPI 3.1 hacia el grafo abierto de literatura científica OpenAlex.", "https://api.openalex.org/works", "https://docs.openalex.org/", "OpenAlex API Documentation", "wd:Q107507571", "works", ["application/json"], ["pagination", "fulltext-search", "filtering"]),
        ("arxiv", "Servicio API arXiv", "Conector hacia el repositorio abierto de preimpresiones arXiv en física, matemáticas, computación y áreas afines.", "https://export.arxiv.org/api/query", "https://info.arxiv.org/help/api/index.html", "arXiv API User Manual", "wd:Q118398", "query", ["application/atom+xml"], ["pagination", "fulltext-search"]),
        ("crossref", "Servicio API Crossref", "Conector hacia el registro oficial de metadatos DOI y citas de Crossref.", "https://api.crossref.org/works", "https://api.crossref.org/swagger-ui/index.html", "Crossref REST API Documentation", "wd:Q5188229", "works", ["application/json"], ["pagination", "fulltext-search", "filtering"]),
        ("semantic-scholar", "Servicio API Semantic Scholar", "Conector hacia el grafo académico de Semantic Scholar con resúmenes, citas e influencia.", "https://api.semanticscholar.org/graph/v1/paper/search", "https://api.semanticscholar.org/api-docs/", "Semantic Scholar Academic Graph API", "wd:Q22908627", "paper/search", ["application/json"], ["pagination", "fulltext-search"]),
        ("europepmc", "Servicio API Europe PMC", "Conector hacia la base abierta de literatura biomédica y ciencias de la vida Europe PMC.", "https://www.ebi.ac.uk/europepmc/webservices/rest/search", "https://europepmc.org/RestfulWebService", "Europe PMC RESTful Web Service", "wd:Q5412157", "search", ["application/json", "application/xml"], ["pagination", "fulltext-search"]),
        ("scielo", "Servicio API SciELO", "Conector hacia la red científica latinoamericana y caribeña SciELO (incluyendo colección SciELO Bolivia).", "https://search.scielo.org/", "https://scielo.readthedocs.io/", "SciELO Technical Documentation", "wd:Q1420342", "search", ["application/json", "text/html"], ["pagination", "fulltext-search"]),
        ("orcid", "Servicio API ORCID", "Conector hacia el registro público de investigadores e identificadores persistentes ORCID.", "https://pub.orcid.org/v3.0/expanded-search/", "https://info.orcid.org/documentation/api-tutorials/", "ORCID Public API Documentation", "wd:Q51044", "expanded-search", ["application/json"], ["pagination", "fulltext-search"]),
        ("federated-search", "Servicio de Búsqueda Federada", "Orquestador local que consulta en paralelo las 7 fuentes bibliográficas, normaliza esquemas y aplica deduplicación por DOI.", "/services/federated-search/openapi.yaml", "/rules/deduplicacion-federada.md", "Regla de deduplicación federada", "wd:Q591041", "federated", ["application/json"], ["fulltext-search"]),
    ]

    _write_lf(
        KNOWLEDGE_DIR / "services" / "index.md",
        """# Servicios bibliográficos

- [OpenAlex](./openalex.md)
- [arXiv](./arxiv.md)
- [Crossref](./crossref.md)
- [Semantic Scholar](./semantic-scholar.md)
- [Europe PMC](./europepmc.md)
- [SciELO](./scielo.md)
- [ORCID](./orcid.md)
- [Búsqueda Federada](./federated-search.md)""",
    )

    for slug, title, desc, resource_url, docs_url, docs_title, wd_ref, selector, formats, caps in services_spec:
        oa_path = KNOWLEDGE_DIR / "services" / slug / "openapi.yaml"
        oa_path.parent.mkdir(parents=True, exist_ok=True)
        oa_path.write_bytes(preserved_openapi[slug])
        oa_sha = _sha256(oa_path)

        src_id = f"{slug}-docs"
        _write_frontmatter_md(
            KNOWLEDGE_DIR / "services" / f"{slug}.md",
            {
                "type": "API Endpoint",
                "title": title,
                "description": desc,
                "resource": resource_url,
                "tags": ["api", "bibliometrics", slug, "TLP:CLEAR"],
                "status": "stable",
                "generated": {"by": "biblio-okf/0.1.0", "at": CORE_AT},
                "sources": [
                    {
                        "id": src_id,
                        "resource": docs_url,
                        "title": docs_title,
                    }
                ],
                "x-odkn": {
                    "labels": {"pref_label": {"es": title, "en": f"{slug} API service"}},
                    "contracts": [
                        {
                            "standard": "openapi/3.1.0",
                            "path": f"/services/{slug}/openapi.yaml",
                            "sha256": oa_sha,
                            "format": "yaml",
                        }
                    ],
                    "relations": [
                        {"predicate": "skos:related", "path": "/concepts/scientific-publication.md"},
                        {"predicate": "skos:related", "path": "/classifications/bibliographic-sources.md"},
                        {"predicate": "skos:exactMatch", "ref": wd_ref},
                    ],
                },
            },
            f"""# {title}

{desc} La especificación de contrato OpenAPI 3.1 reside en `./{slug}/openapi.yaml` y su documentación de referencia está registrada en `{docs_title}`[^{src_id}].

- Concepto relacionado: [Publicación Científica](../concepts/scientific-publication.md)
- Clasificación de fuentes: [Fuentes bibliográficas](../classifications/bibliographic-sources.md)""",
        )

        if slug == "federated-search":
            access_res = [
                {
                    "id": "federated-search-api",
                    "access_kind": "api-stream",
                    "protocol": "openapi-3.1",
                    "contract_ref": f"services/{slug}/openapi.yaml",
                    "connector_id": "biblio-federated",
                    "read_only": True,
                }
            ]
        else:
            access_res = [
                {
                    "id": f"{slug}-api",
                    "access_kind": "data-service",
                    "endpoint_uri": resource_url,
                    "conforms_to": "openapi:3.1",
                    "resource_selector": selector,
                    "supported_formats": formats,
                    "capabilities": caps,
                    "contract_ref": f"services/{slug}/openapi.yaml",
                    "max_features_hint": 200,
                    "read_only": True,
                    "connector_id": f"biblio-{slug}",
                }
            ]
        _write_json(
            KNOWLEDGE_DIR / ".odkn" / "access" / "services" / f"{slug}.access.json",
            {
                "schema_version": "0.4",
                "concept_id": f"services/{slug}",
                "resources": access_res,
            },
        )
        _write_json(
            KNOWLEDGE_DIR / ".odkn" / "policy" / "services" / f"{slug}.policy.json",
            {
                "schema_version": "0.3",
                "concept_id": f"services/{slug}",
                "authoritative": False,
                "access_tier_hint": "L0",
                "client_guardrails": {
                    "allow_external_llm_context": True,
                    "has_personal_data": False,
                },
            },
        )

    # 10. Variables (14 Contract-First DRY variables, Tier 2 -> status: draft)
    variables_spec = [
        (
            "department",
            "Departamento de afiliación institucional",
            "Nombre del departamento de Bolivia asociado a una institución científica (`bolivia_institutions`, 9/9 departamentos) o nivel agregado nacional (`Bolivia` en 164 obras de `bolivia_works`, tratado como 1:0).",
            "/datasets/bolivia-institutions/datapackage.yaml#bolivia_institutions_csv/department",
            ["variable", "geography", "ine-dpa", "TLP:CLEAR"],
            {"pref_label": {"es": "Departamento", "en": "Department"}},
            [
                {"predicate": "skos:closeMatch", "path": "/classifications/bolivia-departments.md"},
                {"predicate": "skos:related", "path": "/variables/codigo-ine-dep.md"},
                {"predicate": "skos:related", "path": "/crosswalks/ciencia-departamentos-a-ine-dpa.md"},
                {"predicate": "skos:related", "path": "/rules/cobertura-territorial-nacional.md"},
            ],
            "dp-inst-dept",
            "/datasets/bolivia-institutions/datapackage.yaml",
            "Contrato Frictionless de instituciones de Bolivia",
            """# Departamento de afiliación institucional

Variable territorial textual vinculada al campo `department` del contrato de instituciones[^dp-inst-dept]. En `bolivia_institutions` cubre los 9/9 departamentos oficiales, mientras que en `bolivia_works` (341 obras atribuidas a departamentos y 164 de cobertura nacional `"Bolivia"`) las filas nacionales se resuelven explícitamente como `1:0` vía [ciencia-departamentos-a-ine-dpa](../crosswalks/ciencia-departamentos-a-ine-dpa.md).

## Advertencias de uso

Para uniones deterministas preferir [`codigo_ine_dep`](./codigo-ine-dep.md) y usar `LEFT JOIN` contra el [crosswalk departamental](../crosswalks/ciencia-departamentos-a-ine-dpa.md) conforme a [cobertura-territorial-nacional](../rules/cobertura-territorial-nacional.md).""",
        ),
        (
            "codigo-ine-dep",
            "Código departamental INE-DPA (01–09)",
            "Código oficial de dos dígitos con cero a la izquierda (`01` Chuquisaca a `09` Pando) conforme a la División Político-Administrativa del INE Bolivia.",
            "/datasets/bolivia-institutions/datapackage.yaml#bolivia_institutions_csv/codigo_ine_dep",
            ["variable", "geography", "ine-dpa", "TLP:CLEAR"],
            {"pref_label": {"es": "Código departamental INE-DPA", "en": "INE-DPA department code (01-09)"}},
            [
                {"predicate": "dct:conformsTo", "path": "/classifications/bolivia-departments.md"},
                {"predicate": "skos:exactMatch", "path": "/classifications/bolivia-departments.md"},
                {"predicate": "dct:conformsTo", "ref": "ine-dpa:departamentos"},
                {"predicate": "skos:related", "path": "/crosswalks/ciencia-departamentos-a-ine-dpa.md"},
            ],
            "dp-inst-ine-dep",
            "/datasets/bolivia-institutions/datapackage.yaml",
            "Contrato Frictionless de instituciones de Bolivia",
            """# Código departamental INE-DPA (`01`–`09`)

Clave territorial canónica de tipo texto (`string`) vinculada a `codigo_ine_dep`[^dp-inst-ine-dep] y gobernada exactamente por [bolivia-departments](../classifications/bolivia-departments.md) y `datos-bo/ine-dpa`. Permite uniones estrictas entre `bolivia_institutions`, `bolivia_works`, `bolivia_dept_disciplines`, `bolivia_inst_disciplines` y `bolivia_inst_collaborations`.

## Advertencias de uso

Leer siempre como texto (`all_varchar=true` en DuckDB) para preservar el cero inicial (`01`..`09`). En `bolivia_works`, el valor vacío `""` indica registro de alcance nacional `1:0`.""",
        ),
        (
            "ror-id",
            "Identificador ROR institucional",
            "URI persistente del Registro de Organizaciones de Investigación (`https://ror.org/<id>`) asignado a cada institución científica verificada de Bolivia.",
            "/datasets/bolivia-institutions/datapackage.yaml#bolivia_institutions_csv/ror_id",
            ["variable", "institution", "ror", "identifier", "TLP:CLEAR"],
            {"pref_label": {"es": "Identificador ROR", "en": "ROR institutional identifier"}},
            [
                {"predicate": "dct:conformsTo", "ref": "https://ror.org/"},
                {"predicate": "skos:related", "path": "/crosswalks/ciencia-instituciones-a-ror.md"},
                {"predicate": "skos:related", "path": "/concepts/research-institution.md"},
            ],
            "dp-inst-ror",
            "/datasets/bolivia-institutions/datapackage.yaml",
            "Contrato Frictionless de instituciones de Bolivia",
            """# Identificador ROR institucional

Identificador persistente de afiliación vinculado al campo `ror_id`[^dp-inst-ror] y trazado con los identificadores OpenAlex en [ciencia-instituciones-a-ror](../crosswalks/ciencia-instituciones-a-ror.md). Permite vincular el directorio institucional con perfiles públicos ORCID (`ror-org-id:`) y redes externas de ciencia abierta.""",
        ),
        (
            "scientific-field",
            "Campo científico (OpenAlex)",
            "Identificador numérico controlado (`11`–`36`) del campo disciplinar amplio según la taxonomía abierta de OpenAlex.",
            "/datasets/bolivia-topics/datapackage.yaml#bolivia_topics_csv/topic_id",
            ["variable", "disciplines", "openalex", "topics", "TLP:CLEAR"],
            {"pref_label": {"es": "Campo científico", "en": "OpenAlex scientific field"}},
            [
                {"predicate": "dct:conformsTo", "path": "/classifications/scientific-fields.md"},
                {"predicate": "skos:exactMatch", "path": "/classifications/scientific-fields.md"},
                {"predicate": "skos:related", "path": "/crosswalks/ciencia-disciplinas-a-openalex.md"},
            ],
            "dp-topics-field",
            "/datasets/bolivia-topics/datapackage.yaml",
            "Contrato Frictionless de disciplinas científicas de Bolivia",
            """# Campo científico (OpenAlex)

Variable categórica exacta vinculada al identificador disciplinar de `bolivia_topics`[^dp-topics-field] y gobernada por la [clasificación `scientific-fields`](../classifications/scientific-fields.md). Se reutiliza como `field_id` en `bolivia_works`, `bolivia_dept_disciplines` y `bolivia_inst_disciplines`.""",
        ),
        (
            "bibliographic-source",
            "Fuente bibliográfica",
            "Código canónico de la base o registro bibliográfico (`openalex`, `crossref`, `europepmc`, `scielo`, `arxiv`, `semantic_scholar`, `orcid`).",
            "/datasets/bolivia-source-coverage/datapackage.yaml#bolivia_source_coverage_csv/source_code",
            ["variable", "sources", "provenance", "federated", "TLP:CLEAR"],
            {"pref_label": {"es": "Fuente bibliográfica", "en": "Bibliographic source code"}},
            [
                {"predicate": "dct:conformsTo", "path": "/classifications/bibliographic-sources.md"},
                {"predicate": "skos:exactMatch", "path": "/classifications/bibliographic-sources.md"},
                {"predicate": "skos:related", "path": "/rules/corroboracion-multifuente.md"},
            ],
            "dp-src-code",
            "/datasets/bolivia-source-coverage/datapackage.yaml",
            "Contrato Frictionless de cobertura por fuente bibliográfica",
            """# Fuente bibliográfica

Variable categórica exacta vinculada al campo `source_code` de [bolivia-source-coverage](../datasets/bolivia-source-coverage.md)[^dp-src-code] y gobernada por la [clasificación `bibliographic-sources`](../classifications/bibliographic-sources.md), cuyos códigos remiten a los servicios OpenAPI en `../services/`.""",
        ),
        (
            "corroboration-count",
            "Conteo de fuentes corroborantes",
            "Número entero (>= 1) de fuentes bibliográficas independientes que confirman una misma publicación verificada dentro del corpus nacional.",
            "/datasets/bolivia-science-works/datapackage.yaml#bolivia_works_csv/sources_count",
            ["variable", "corroboration", "provenance", "data-quality", "TLP:CLEAR"],
            {"pref_label": {"es": "Fuentes corroborantes", "en": "Corroborating sources count"}},
            [
                {"predicate": "skos:related", "path": "/rules/corroboracion-multifuente.md"},
                {"predicate": "skos:related", "path": "/datasets/bolivia-source-coverage.md"},
            ],
            "dp-works-corr",
            "/datasets/bolivia-science-works/datapackage.yaml",
            "Contrato Frictionless de publicaciones de Bolivia",
            """# Conteo de fuentes corroborantes

Medida de respaldo bibliográfico vinculada al campo `sources_count`[^dp-works-corr]. Un valor `>= 2` indica confirmación cruzada entre catálogos independientes según la [regla de corroboración multifuente](../rules/corroboracion-multifuente.md); en el corte actual, 340/505 publicaciones (`67.33%`) cumplen este criterio.""",
        ),
        (
            "rca-specialization",
            "Índice de Ventaja Comparativa Revelada (RCA)",
            "Índice adimensional no aditivo que mide la especialización relativa de un departamento en un campo científico frente a la estructura disciplinaria nacional de Bolivia.",
            "/datasets/bolivia-dept-disciplines/datapackage.yaml#bolivia_dept_disciplines_csv/rca_index",
            ["variable", "disciplines", "rca", "specialization", "TLP:CLEAR"],
            {"pref_label": {"es": "Índice de especialización (RCA)", "en": "Revealed Comparative Advantage (RCA) index"}},
            [
                {"predicate": "skos:related", "path": "/datasets/bolivia-dept-disciplines.md"},
                {"predicate": "skos:related", "path": "/classifications/scientific-fields.md"},
                {"predicate": "skos:related", "path": "/classifications/bolivia-departments.md"},
            ],
            "dp-dept-rca",
            "/datasets/bolivia-dept-disciplines/datapackage.yaml",
            "Contrato Frictionless de matriz departamental de disciplinas",
            """# Índice de Ventaja Comparativa Revelada (`rca_index`)

Indicador intensivo no aditivo vinculado al campo `rca_index` de [bolivia-dept-disciplines](../datasets/bolivia-dept-disciplines.md)[^dp-dept-rca].

## Fórmula y lectura

Para el departamento `d` y la disciplina `f`:

- `RCA(d, f) = (w_df / w_d) / (w_f / w_total)`, donde `w_df` son las obras del departamento `d` en la disciplina `f`, `w_d` el total departamental, `w_f` el total nacional en la disciplina `f` y `w_total` el total nacional agregado.
- Un valor `RCA > 1.0` indica especialización comparativa del departamento en esa disciplina por encima del promedio nacional; no debe sumarse ni promediarse sin recalcular desde los conteos base.""",
        ),
        (
            "oa-status",
            "Modalidad de acceso abierto",
            "Categoría controlada que indica la vía de acceso abierto (`diamond`, `gold`, `green`, `hybrid`, `bronze`, `closed`) de cada publicación científica.",
            "/datasets/bolivia-science-works/datapackage.yaml#bolivia_works_csv/oa_status",
            ["variable", "open-access", "TLP:CLEAR"],
            {"pref_label": {"es": "Modalidad de acceso abierto", "en": "Open Access status"}},
            [
                {"predicate": "dct:conformsTo", "path": "/classifications/oa-status.md"},
                {"predicate": "skos:exactMatch", "path": "/classifications/oa-status.md"},
                {"predicate": "skos:related", "path": "/concepts/open-access.md"},
            ],
            "dp-works-oa",
            "/datasets/bolivia-science-works/datapackage.yaml",
            "Contrato Frictionless de publicaciones de Bolivia",
            """# Modalidad de acceso abierto

Variable categórica exacta vinculada al campo `oa_status` de publicaciones[^dp-works-oa] y gobernada por la [clasificación `oa-status`](../classifications/oa-status.md).""",
        ),
        (
            "institution-type",
            "Tipo de institución científica",
            "Categoría institucional (`education`, `government`, `archive`, `other`) según taxonomía ROR/OpenAlex.",
            "/datasets/bolivia-institutions/datapackage.yaml#bolivia_institutions_csv/institution_type",
            ["variable", "institution", "ror", "TLP:CLEAR"],
            {"pref_label": {"es": "Tipo de institución", "en": "Institution type"}},
            [
                {"predicate": "dct:conformsTo", "path": "/classifications/institution-type.md"},
                {"predicate": "skos:exactMatch", "path": "/classifications/institution-type.md"},
                {"predicate": "skos:related", "path": "/concepts/research-institution.md"},
            ],
            "dp-inst-type",
            "/datasets/bolivia-institutions/datapackage.yaml",
            "Contrato Frictionless de instituciones de Bolivia",
            """# Tipo de institución científica

Variable categórica exacta vinculada al campo `institution_type` de instituciones[^dp-inst-type] y gobernada por la [clasificación `institution-type`](../classifications/institution-type.md).""",
        ),
        (
            "work-type",
            "Tipo de publicación científica",
            "Tipología documental (`article`, `preprint`, `review`, `book`, `report`, `dataset`, entre otros) de cada registro del corpus boliviano.",
            "/datasets/bolivia-science-works/datapackage.yaml#bolivia_works_csv/work_type",
            ["variable", "publication", "TLP:CLEAR"],
            {"pref_label": {"es": "Tipo de publicación", "en": "Work type"}},
            [
                {"predicate": "dct:conformsTo", "path": "/classifications/work-type.md"},
                {"predicate": "skos:exactMatch", "path": "/classifications/work-type.md"},
                {"predicate": "skos:related", "path": "/concepts/scientific-publication.md"},
            ],
            "dp-works-type",
            "/datasets/bolivia-science-works/datapackage.yaml",
            "Contrato Frictionless de publicaciones de Bolivia",
            """# Tipo de publicación científica

Variable categórica exacta vinculada al campo `work_type` de publicaciones[^dp-works-type] y gobernada por la [clasificación `work-type`](../classifications/work-type.md).""",
        ),
        (
            "oa-rate",
            "Tasa de acceso abierto (%)",
            "Porcentaje de publicaciones disponibles en acceso abierto respecto al total de obras; medida intensiva no aditiva que debe recalcularse desde numerador y denominador.",
            "/datasets/bolivia-annual/datapackage.yaml#bolivia_annual_csv/oa_rate",
            ["variable", "open-access", "rate", "TLP:CLEAR"],
            {"pref_label": {"es": "Tasa de acceso abierto", "en": "Open Access rate (%)"}},
            [
                {"predicate": "skos:related", "path": "/concepts/open-access.md"},
                {"predicate": "skos:related", "path": "/metrics/bolivia-science-kpis.md"},
            ],
            "dp-annual-oa",
            "/datasets/bolivia-annual/datapackage.yaml",
            "Contrato Frictionless de serie anual",
            """# Tasa de acceso abierto (%)

Indicador intensivo (`oa_works_count / works_count * 100`) vinculado al contrato de serie anual[^dp-annual-oa]. No debe sumarse ni promediarse sin ponderación al agregar períodos.""",
        ),
        (
            "cited-by-count",
            "Conteo de citas acumuladas",
            "Número total de citas bibliográficas recibidas por una publicación, institución, país socio o año; medida extensiva aditiva dentro del mismo nivel de desagregación.",
            "/datasets/bolivia-science-works/datapackage.yaml#bolivia_works_csv/cited_by_count",
            ["variable", "citations", "bibliometrics", "TLP:CLEAR"],
            {"pref_label": {"es": "Citas acumuladas", "en": "Citation count"}},
            [
                {"predicate": "skos:related", "path": "/concepts/scientific-publication.md"},
                {"predicate": "skos:related", "path": "/metrics/bolivia-science-kpis.md"},
            ],
            "dp-works-cit",
            "/datasets/bolivia-science-works/datapackage.yaml",
            "Contrato Frictionless de publicaciones de Bolivia",
            """# Conteo de citas acumuladas

Medida bibliométrica de impacto vinculada al campo `cited_by_count`[^dp-works-cit]. Al cruzar instituciones coautoras o países socios puede existir doble conteo de obras compartidas.""",
        ),
        (
            "intl-collab-rate",
            "Tasa de colaboración internacional (%)",
            "Porcentaje anual de publicaciones bolivianas con al menos una institución coautora fuera de Bolivia; medida intensiva no aditiva.",
            "/datasets/bolivia-annual/datapackage.yaml#bolivia_annual_csv/intl_collab_rate",
            ["variable", "collaboration", "rate", "TLP:CLEAR"],
            {"pref_label": {"es": "Tasa de colaboración internacional", "en": "International collaboration rate (%)"}},
            [
                {"predicate": "skos:related", "path": "/datasets/bolivia-collaborations.md"},
                {"predicate": "skos:related", "path": "/computations/international-collab-bo.md"},
            ],
            "dp-annual-intl",
            "/datasets/bolivia-annual/datapackage.yaml",
            "Contrato Frictionless de serie anual",
            """# Tasa de colaboración internacional (%)

Proporción de obras con coautoría internacional (`intl_collab_works / works_count * 100`) vinculada al contrato de serie anual[^dp-annual-intl].""",
        ),
        (
            "h-index-est",
            "Índice h estimado institucional",
            "Estimación del índice h institucional calculada sobre la distribución de citas observadas; medida no aditiva.",
            "/datasets/bolivia-institutions/datapackage.yaml#bolivia_institutions_csv/h_index_est",
            ["variable", "institutions", "bibliometrics", "TLP:CLEAR"],
            {"pref_label": {"es": "Índice h estimado", "en": "Estimated institutional h-index"}},
            [
                {"predicate": "skos:related", "path": "/concepts/research-institution.md"},
                {"predicate": "skos:related", "path": "/computations/institution-ranking-bo.md"},
            ],
            "dp-inst-h",
            "/datasets/bolivia-institutions/datapackage.yaml",
            "Contrato Frictionless de instituciones de Bolivia",
            """# Índice h estimado institucional

Indicador no aditivo de productividad e impacto institucional vinculado al campo `h_index_est`[^dp-inst-h]. No debe sumarse al agregar departamentos.""",
        ),
    ]

    _write_lf(
        KNOWLEDGE_DIR / "variables" / "index.md",
        """# Variables compartidas (Contract-First)

- [Departamento de afiliación institucional](./department.md)
- [Código departamental INE-DPA (01–09)](./codigo-ine-dep.md)
- [Identificador ROR institucional](./ror-id.md)
- [Campo científico (OpenAlex)](./scientific-field.md)
- [Fuente bibliográfica](./bibliographic-source.md)
- [Conteo de fuentes corroborantes](./corroboration-count.md)
- [Índice de Ventaja Comparativa Revelada (RCA)](./rca-specialization.md)
- [Modalidad de acceso abierto](./oa-status.md)
- [Tipo de institución científica](./institution-type.md)
- [Tipo de publicación científica](./work-type.md)
- [Tasa de acceso abierto (%)](./oa-rate.md)
- [Conteo de citas acumuladas](./cited-by-count.md)
- [Tasa de colaboración internacional (%)](./intl-collab-rate.md)
- [Índice h estimado institucional](./h-index-est.md)""",
    )
    for slug, title, desc, res_ref, tags, labels, relations, src_id, src_res, src_title, body in variables_spec:
        _write_frontmatter_md(
            KNOWLEDGE_DIR / "variables" / f"{slug}.md",
            {
                "type": "Variable",
                "title": title,
                "description": desc,
                "resource": res_ref,
                "tags": tags,
                "status": "draft",
                "generated": {"by": AGENT_BY, "at": GENERATED_AT},
                "sources": [{"id": src_id, "resource": src_res, "title": src_title}],
                "x-odkn": {"labels": labels, "relations": relations},
            },
            body,
        )

    # 11. Computations (7 Attested Computation concepts: 3 existing stable + 4 new draft)
    computations_spec: list[tuple[Any, ...]] = [
        (
            "annual-production-bo",
            "stable",
            "biblio-okf/0.1.0",
            HARVEST_AT,
            "Producción científica anual de Bolivia",
            "Consulta SQL sancionada en DuckDB para obtener la evolución anual de publicaciones, acceso abierto, citas y colaboración internacional de Bolivia.",
            ["computation", "duckdb", "annual", "bolivia", "TLP:CLEAR"],
            [
                {"name": "year_from", "type": "integer", "required": False},
                {"name": "year_to", "type": "integer", "required": False},
            ],
            [
                {"id": "bolivia-annual-table", "resource": "/datasets/bolivia-annual/bolivia_annual.csv", "title": "Serie anual de producción científica de Bolivia"},
            ],
            [{"relation": "prov:used", "path": "/datasets/bolivia-annual.md"}],
            [{"predicate": "dct:spatial", "path": "/concepts/bolivia.md"}],
            "Consulta sancionada sobre `Serie anual de producción científica de Bolivia`[^bolivia-annual-table], ejecutada en DuckDB conforme a la [guía de ejecución](../skills/run-duckdb.md) y verificable mediante `/attesters/sql_equality.py`.",
            """SELECT
  year,
  works_count,
  oa_works_count,
  closed_works_count,
  oa_rate,
  cited_by_count,
  avg_citations,
  intl_collab_works,
  intl_collab_rate,
  active_institutions
FROM annual
WHERE year >= @year_from
  AND year <= @year_to
ORDER BY year ASC""",
        ),
        (
            "institution-ranking-bo",
            "stable",
            "biblio-okf/0.1.0",
            HARVEST_AT,
            "Ranking de instituciones científicas de Bolivia",
            "Consulta SQL sancionada en DuckDB para ordenar instituciones bolivianas por volumen de publicaciones, citas, acceso abierto e índice h estimado.",
            ["computation", "duckdb", "institutions", "bolivia", "TLP:CLEAR"],
            [
                {"name": "limit", "type": "integer", "required": False},
            ],
            [
                {"id": "bolivia-institutions-table", "resource": "/datasets/bolivia-institutions/bolivia_institutions.csv", "title": "Directorio de instituciones científicas de Bolivia"},
            ],
            [{"relation": "prov:used", "path": "/datasets/bolivia-institutions.md"}],
            [{"predicate": "dct:spatial", "path": "/concepts/bolivia.md"}],
            "Consulta sancionada sobre `Directorio de instituciones científicas de Bolivia`[^bolivia-institutions-table], ejecutada en DuckDB conforme a la [guía de ejecución](../skills/run-duckdb.md) y verificable mediante `/attesters/sql_equality.py`.",
            """SELECT
  rank,
  institution_id,
  name,
  short_name,
  department,
  codigo_ine_dep,
  institution_type,
  works_count,
  oa_works_count,
  oa_rate,
  cited_by_count,
  avg_citations,
  h_index_est,
  intl_collab_rate,
  orcid_researchers_count,
  top_discipline
FROM institutions
ORDER BY works_count DESC
LIMIT @limit""",
        ),
        (
            "international-collab-bo",
            "stable",
            "biblio-okf/0.1.0",
            HARVEST_AT,
            "Colaboración científica internacional de Bolivia",
            "Consulta SQL sancionada en DuckDB para resumir coautorías internacionales de Bolivia por país socio, región y participación porcentual.",
            ["computation", "duckdb", "collaboration", "bolivia", "TLP:CLEAR"],
            [
                {"name": "limit", "type": "integer", "required": False},
            ],
            [
                {"id": "bolivia-collaborations-table", "resource": "/datasets/bolivia-collaborations/bolivia_collaborations.csv", "title": "Red de colaboración internacional de Bolivia"},
            ],
            [{"relation": "prov:used", "path": "/datasets/bolivia-collaborations.md"}],
            [{"predicate": "dct:spatial", "path": "/concepts/bolivia.md"}],
            "Consulta sancionada sobre `Red de colaboración internacional de Bolivia`[^bolivia-collaborations-table], ejecutada en DuckDB conforme a la [guía de ejecución](../skills/run-duckdb.md) y verificable mediante `/attesters/sql_equality.py`.",
            """SELECT
  country_code,
  country_name,
  region_code,
  region,
  shared_works_count,
  oa_shared_works_count,
  oa_rate,
  cited_by_count,
  avg_citations,
  share_of_intl_pct,
  top_shared_discipline
FROM collaborations
ORDER BY shared_works_count DESC
LIMIT @limit""",
        ),
        (
            "dept-discipline-matrix-bo",
            "draft",
            AGENT_BY,
            GENERATED_AT,
            "Matriz departamental por disciplina científica de Bolivia",
            "Consulta SQL en DuckDB con LEFT JOIN preservando los 9 departamentos INE-DPA (01–09) y su especialización disciplinaria (RCA y acceso abierto).",
            ["computation", "duckdb", "departments", "disciplines", "rca", "TLP:CLEAR"],
            [
                {"name": "codigo_ine_dep", "type": "string", "required": False},
                {"name": "limit", "type": "integer", "required": False},
            ],
            [
                {"id": "cls-depts-csv", "resource": "/classifications/bolivia-departments/bolivia_departments.csv", "title": "Clasificación de departamentos INE-DPA (01-09)"},
                {"id": "ds-dept-disc-csv", "resource": "/datasets/bolivia-dept-disciplines/bolivia_dept_disciplines.csv", "title": "Matriz departamental de especialización disciplinaria"},
            ],
            [
                {"relation": "prov:used", "path": "/classifications/bolivia-departments.md"},
                {"relation": "prov:used", "path": "/datasets/bolivia-dept-disciplines.md"},
            ],
            [
                {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                {"predicate": "skos:related", "path": "/variables/rca-specialization.md"},
            ],
            "Cruza la clasificación oficial `bolivia_departments`[^cls-depts-csv] (cargada con `all_varchar=true` para preservar `01`–`09`) mediante `LEFT JOIN` contra `bolivia_dept_disciplines`[^ds-dept-disc-csv], ejecutada según la [guía de ejecución](../skills/run-duckdb.md) y verificable mediante `/attesters/sql_equality.py`.",
            """SELECT
  d.ine_dpa_code AS codigo_ine_dep,
  d.label_es AS department,
  d.sigla,
  m.field_id,
  m.field_name,
  COALESCE(m.works_count, 0) AS works_count,
  COALESCE(m.oa_works_count, 0) AS oa_works_count,
  COALESCE(m.oa_rate, 0.0) AS oa_rate,
  COALESCE(m.cited_by_count, 0) AS cited_by_count,
  COALESCE(m.dept_share_pct, 0.0) AS dept_share_pct,
  COALESCE(m.rca_index, 0.0) AS rca_index
FROM bolivia_departments AS d
LEFT JOIN dept_disciplines AS m
  ON d.ine_dpa_code = m.codigo_ine_dep
WHERE (@codigo_ine_dep IS NULL OR d.ine_dpa_code = @codigo_ine_dep)
ORDER BY d.ine_dpa_code ASC, works_count DESC
LIMIT @limit""",
        ),
        (
            "institution-profile-bo",
            "draft",
            AGENT_BY,
            GENERATED_AT,
            "Perfil bibliométrico integral por institución boliviana",
            "Consulta SQL en DuckDB que integra métricas institucionales, departamento INE-DPA, especialización disciplinaria y red de socios internacionales para una institución verificada.",
            ["computation", "duckdb", "institutions", "profile", "bolivia", "TLP:CLEAR"],
            [
                {"name": "institution_id", "type": "string", "required": True},
            ],
            [
                {"id": "ds-inst-prof-csv", "resource": "/datasets/bolivia-institutions/bolivia_institutions.csv", "title": "Directorio de instituciones científicas de Bolivia"},
                {"id": "ds-inst-disc-csv", "resource": "/datasets/bolivia-inst-disciplines/bolivia_inst_disciplines.csv", "title": "Disciplinas por institución boliviana"},
                {"id": "ds-inst-collab-csv", "resource": "/datasets/bolivia-inst-collaborations/bolivia_inst_collaborations.csv", "title": "Colaboración internacional por institución"},
                {"id": "cls-dept-prof-csv", "resource": "/classifications/bolivia-departments/bolivia_departments.csv", "title": "Clasificación de departamentos INE-DPA (01-09)"},
            ],
            [
                {"relation": "prov:used", "path": "/datasets/bolivia-institutions.md"},
                {"relation": "prov:used", "path": "/datasets/bolivia-inst-disciplines.md"},
                {"relation": "prov:used", "path": "/datasets/bolivia-inst-collaborations.md"},
                {"relation": "prov:used", "path": "/classifications/bolivia-departments.md"},
            ],
            [
                {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                {"predicate": "skos:related", "path": "/concepts/research-institution.md"},
            ],
            "Construye el perfil 360° de una institución verificada combinando `bolivia_institutions`[^ds-inst-prof-csv], `bolivia_departments`[^cls-dept-prof-csv] (`all_varchar=true`), `bolivia_inst_disciplines`[^ds-inst-disc-csv] y `bolivia_inst_collaborations`[^ds-inst-collab-csv], ejecutado en DuckDB conforme a la [guía de ejecución](../skills/run-duckdb.md).",
            """WITH disc_summary AS (
  SELECT
    institution_id,
    COUNT(DISTINCT field_id) AS active_fields_count
  FROM inst_disciplines
  GROUP BY institution_id
),
collab_summary AS (
  SELECT
    institution_id,
    COUNT(DISTINCT country_code) AS partner_countries_count,
    SUM(shared_works_count) AS total_shared_works
  FROM inst_collaborations
  GROUP BY institution_id
)
SELECT
  i.institution_id,
  i.name,
  i.short_name,
  i.ror_id,
  i.codigo_ine_dep,
  d.label_es AS department,
  d.sigla,
  i.institution_type,
  i.works_count,
  i.oa_works_count,
  i.oa_rate,
  i.cited_by_count,
  i.h_index_est,
  i.intl_collab_rate,
  i.orcid_researchers_count,
  i.scielo_works_count,
  i.corpus_works_count,
  COALESCE(ds.active_fields_count, 0) AS active_fields_count,
  COALESCE(cs.partner_countries_count, 0) AS partner_countries_count,
  COALESCE(cs.total_shared_works, 0) AS total_shared_works
FROM institutions AS i
LEFT JOIN bolivia_departments AS d
  ON i.codigo_ine_dep = d.ine_dpa_code
LEFT JOIN disc_summary AS ds
  ON i.institution_id = ds.institution_id
LEFT JOIN collab_summary AS cs
  ON i.institution_id = cs.institution_id
WHERE i.institution_id = @institution_id""",
        ),
        (
            "source-corroboration-bo",
            "draft",
            AGENT_BY,
            GENERATED_AT,
            "Corroboración multifuente y cobertura SciELO Bolivia",
            "Consulta SQL en DuckDB que audita la cobertura y tasa de corroboración de las 7 fuentes bibliográficas junto con el desglose de obras corroboradas y SciELO Bolivia en el corpus.",
            ["computation", "duckdb", "sources", "corroboration", "scielo", "TLP:CLEAR"],
            [
                {"name": "min_sources", "type": "integer", "required": False},
            ],
            [
                {"id": "ds-works-src-csv", "resource": "/datasets/bolivia-science-works/bolivia_works.csv", "title": "Corpus de publicaciones científicas de Bolivia"},
                {"id": "ds-src-cov-csv", "resource": "/datasets/bolivia-source-coverage/bolivia_source_coverage.csv", "title": "Cobertura por fuente bibliográfica de Bolivia"},
                {"id": "cls-bib-src-csv", "resource": "/classifications/bibliographic-sources/bibliographic_sources.csv", "title": "Clasificación de fuentes bibliográficas federadas"},
            ],
            [
                {"relation": "prov:used", "path": "/datasets/bolivia-science-works.md"},
                {"relation": "prov:used", "path": "/datasets/bolivia-source-coverage.md"},
                {"relation": "prov:used", "path": "/classifications/bibliographic-sources.md"},
            ],
            [
                {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                {"predicate": "skos:related", "path": "/rules/corroboracion-multifuente.md"},
            ],
            "Contrasta `bolivia_source_coverage`[^ds-src-cov-csv] y la clasificación `bibliographic_sources`[^cls-bib-src-csv] frente a los registros individuales de `bolivia_works`[^ds-works-src-csv], verificando la tasa de corroboración multifuente y el aporte de SciELO Bolivia bajo la [guía de ejecución](../skills/run-duckdb.md).",
            """WITH corpus_stats AS (
  SELECT
    COUNT(*) AS corpus_total,
    SUM(CASE WHEN sources_count >= COALESCE(@min_sources, 2) THEN 1 ELSE 0 END) AS corpus_corroborated,
    SUM(CASE WHEN is_scielo_bolivia THEN 1 ELSE 0 END) AS scielo_bolivia_works
  FROM works
)
SELECT
  b.code AS source_code,
  b.label_es AS source_label_es,
  b.source_role,
  sc.harvest_status,
  sc.works_total,
  sc.unique_works_count,
  sc.corroborated_works_count,
  sc.corroboration_rate,
  sc.oa_rate,
  sc.with_doi_pct,
  sc.with_orcid_pct,
  cs.corpus_total,
  cs.corpus_corroborated,
  cs.scielo_bolivia_works
FROM bibliographic_sources AS b
LEFT JOIN source_coverage AS sc
  ON b.code = sc.source_code
CROSS JOIN corpus_stats AS cs
ORDER BY sc.works_total DESC""",
        ),
        (
            "works-territorial-coverage-bo",
            "draft",
            AGENT_BY,
            GENERATED_AT,
            "Cobertura territorial del corpus con preservación explícita 1:0",
            "Consulta SQL en DuckDB con LEFT JOIN entre publicaciones verificadas y el crosswalk departamental INE-DPA, preservando explícitamente las 164 obras nacionales 1:0.",
            ["computation", "duckdb", "territorio", "ine-dpa", "crosswalk", "TLP:CLEAR"],
            [
                {"name": "year_from", "type": "integer", "required": False},
                {"name": "year_to", "type": "integer", "required": False},
            ],
            [
                {"id": "ds-works-terr-csv", "resource": "/datasets/bolivia-science-works/bolivia_works.csv", "title": "Corpus de publicaciones científicas de Bolivia"},
                {"id": "cw-ine-terr-csv", "resource": "/crosswalks/ciencia-departamentos-a-ine-dpa/ciencia_departamentos_a_ine_dpa.csv", "title": "Crosswalk departamental Ciencia Bolivia a INE-DPA"},
            ],
            [
                {"relation": "prov:used", "path": "/datasets/bolivia-science-works.md"},
                {"relation": "prov:used", "path": "/crosswalks/ciencia-departamentos-a-ine-dpa.md"},
            ],
            [
                {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                {"predicate": "skos:related", "path": "/rules/cobertura-territorial-nacional.md"},
            ],
            "Ejecuta un `LEFT JOIN` entre `bolivia_works`[^ds-works-terr-csv] y `ciencia_departamentos_a_ine_dpa`[^cw-ine-terr-csv] (cargado con `all_varchar=true` para preservar `01`–`09`), contabilizando las 341 obras departamentales `1:1` junto con las 164 obras nacionales `1:0` sin descartar ninguna fila conforme a [cobertura-territorial-nacional](../rules/cobertura-territorial-nacional.md).",
            """SELECT
  w.department AS raw_department,
  COALESCE(cw.target_code, '') AS codigo_ine_dep,
  COALESCE(cw.cardinality, '1:0') AS cardinality,
  COALESCE(cw.rule_ref, '') AS rule_ref,
  COUNT(*) AS works_count,
  SUM(CASE WHEN w.is_open_access THEN 1 ELSE 0 END) AS oa_works_count,
  SUM(CASE WHEN w.sources_count >= 2 THEN 1 ELSE 0 END) AS corroborated_works_count,
  SUM(w.cited_by_count) AS total_citations
FROM works AS w
LEFT JOIN ciencia_departamentos_a_ine_dpa AS cw
  ON w.department = cw.source_code
WHERE (@year_from IS NULL OR w.year >= @year_from)
  AND (@year_to IS NULL OR w.year <= @year_to)
GROUP BY w.department, cw.target_code, cw.cardinality, cw.rule_ref
ORDER BY codigo_ine_dep ASC, works_count DESC""",
        ),
    ]

    _write_lf(
        KNOWLEDGE_DIR / "computations" / "index.md",
        """# Cómputos atestiguados

- [Producción científica anual de Bolivia](./annual-production-bo.md)
- [Ranking de instituciones científicas de Bolivia](./institution-ranking-bo.md)
- [Colaboración científica internacional de Bolivia](./international-collab-bo.md)
- [Matriz departamental por disciplina científica de Bolivia](./dept-discipline-matrix-bo.md)
- [Perfil bibliométrico integral por institución boliviana](./institution-profile-bo.md)
- [Corroboración multifuente y cobertura SciELO Bolivia](./source-corroboration-bo.md)
- [Cobertura territorial del corpus con preservación explícita 1:0](./works-territorial-coverage-bo.md)""",
    )

    for (
        slug,
        status,
        gen_by,
        gen_at,
        title,
        desc,
        tags,
        params,
        sources,
        lineage,
        relations,
        prose_intro,
        sql_block,
    ) in computations_spec:
        _write_frontmatter_md(
            KNOWLEDGE_DIR / "computations" / f"{slug}.md",
            {
                "type": "Attested Computation",
                "title": title,
                "description": desc,
                "tags": tags,
                "status": status,
                "runtime": "duckdb",
                "parameters": params,
                "executor": {
                    "resource": "/skills/run-duckdb.md",
                    "receipt": ["executed_sql", "row_count", "columns"],
                },
                "attester": {"resource": "/attesters/sql_equality.py"},
                "generated": {"by": gen_by, "at": gen_at},
                "sources": sources,
                "x-odkn": {
                    "labels": {"pref_label": {"es": title, "en": slug}},
                    "lineage": lineage,
                    "relations": relations,
                },
            },
            f"""# {title}

{prose_intro}

# Computation

```sql
{sql_block}
```""",
        )

    # 12. Metrics (1)
    _write_lf(
        KNOWLEDGE_DIR / "metrics" / "index.md",
        """# Métricas del observatorio

- [Indicadores clave de Ciencia Abierta Bolivia](./bolivia-science-kpis.md)""",
    )
    _write_frontmatter_md(
        KNOWLEDGE_DIR / "metrics" / "bolivia-science-kpis.md",
        {
            "type": "Metric",
            "title": "Indicadores clave de Ciencia Abierta Bolivia",
            "description": "Conjunto de indicadores bibliométricos nacionales, territoriales, institucionales y de corroboración multifuente de Bolivia derivados de los siete cómputos atestiguados del paquete.",
            "tags": ["metric", "kpi", "bolivia", "open-science", "TLP:CLEAR"],
            "status": "stable",
            "generated": {"by": "biblio-okf/0.1.0", "at": HARVEST_AT},
            "sources": [
                {
                    "id": "comp-annual",
                    "resource": "/computations/annual-production-bo.md",
                    "title": "Cómputo de producción anual de Bolivia",
                },
                {
                    "id": "comp-inst",
                    "resource": "/computations/institution-ranking-bo.md",
                    "title": "Cómputo de ranking institucional de Bolivia",
                },
                {
                    "id": "comp-collab",
                    "resource": "/computations/international-collab-bo.md",
                    "title": "Cómputo de colaboración internacional de Bolivia",
                },
                {
                    "id": "comp-dept-disc",
                    "resource": "/computations/dept-discipline-matrix-bo.md",
                    "title": "Cómputo de matriz departamental por disciplina",
                },
                {
                    "id": "comp-inst-prof",
                    "resource": "/computations/institution-profile-bo.md",
                    "title": "Cómputo de perfil institucional integral",
                },
                {
                    "id": "comp-src-corr",
                    "resource": "/computations/source-corroboration-bo.md",
                    "title": "Cómputo de corroboración multifuente",
                },
                {
                    "id": "comp-works-terr",
                    "resource": "/computations/works-territorial-coverage-bo.md",
                    "title": "Cómputo de cobertura territorial con preservación 1:0",
                },
            ],
            "x-odkn": {
                "labels": {
                    "pref_label": {
                        "es": "Indicadores clave de Ciencia Abierta Bolivia",
                        "en": "Bolivia Open Science KPIs",
                    }
                },
                "lineage": [
                    {"relation": "prov:wasDerivedFrom", "path": "/computations/annual-production-bo.md"},
                    {"relation": "prov:wasDerivedFrom", "path": "/computations/institution-ranking-bo.md"},
                    {"relation": "prov:wasDerivedFrom", "path": "/computations/international-collab-bo.md"},
                    {"relation": "prov:wasDerivedFrom", "path": "/computations/dept-discipline-matrix-bo.md"},
                    {"relation": "prov:wasDerivedFrom", "path": "/computations/institution-profile-bo.md"},
                    {"relation": "prov:wasDerivedFrom", "path": "/computations/source-corroboration-bo.md"},
                    {"relation": "prov:wasDerivedFrom", "path": "/computations/works-territorial-coverage-bo.md"},
                ],
                "relations": [
                    {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                    {"predicate": "dcat:theme", "path": "/concepts/open-access.md"},
                ],
            },
        },
        """# Indicadores clave de Ciencia Abierta Bolivia

Consolida las métricas principales del sistema científico boliviano a partir de los siete cómputos atestiguados del paquete:

- **Producción anual y acceso abierto**: derivado del [cómputo anual](../computations/annual-production-bo.md)[^comp-annual] (19,975 obras limpias 2010–2026, 80.42% acceso abierto, 48.54% colaboración internacional).
- **Desempeño institucional y cobertura 9/9 departamentos**: derivado del [ranking de instituciones](../computations/institution-ranking-bo.md)[^comp-inst] y del [perfil institucional integral](../computations/institution-profile-bo.md)[^comp-inst-prof] (47 instituciones verificadas, 24,132 perfiles ORCID).
- **Coautoría y redes externas**: derivado del [cómputo de colaboración internacional](../computations/international-collab-bo.md)[^comp-collab] (25 países socios limpios).
- **Especialización territorial por disciplina (RCA)**: derivado de la [matriz departamental por disciplina](../computations/dept-discipline-matrix-bo.md)[^comp-dept-disc].
- **Corroboración multifuente y SciELO Bolivia**: derivado del [cómputo de corroboración multifuente](../computations/source-corroboration-bo.md)[^comp-src-corr] (340/505 = 67.33% corroboradas, 86 artículos SciELO Bolivia diamante).
- **Cobertura territorial del corpus (`1:1` + `1:0`)**: derivado del [cómputo de cobertura territorial](../computations/works-territorial-coverage-bo.md)[^comp-works-terr] (341 obras departamentales + 164 nacionales `1:0`).""",
    )


if __name__ == "__main__":
    build_knowledge()
    print(f"Built self-contained ODKN knowledge package at {KNOWLEDGE_DIR}")
