"""Build the self-contained ODKN v0.4 / OKF v0.3 knowledge package under `knowledge/`.

Generates:
- `knowledge/index.md` & `knowledge/log.md`
- `knowledge/concepts/` (4 SKOS concepts)
- `knowledge/datasets/` (5 datasets with vendored CSV + Parquet + `datapackage.yaml`)
- `knowledge/services/` (8 API endpoints with vendored `openapi.yaml`)
- `knowledge/classifications/` (4 controlled vocabularies, `status: draft`, CSV + Parquet + `datapackage.yaml`)
- `knowledge/crosswalks/` (1 XKOS crosswalk to `datos-bo/ine-dpa` with explicit `1:0` quarantine, `status: draft`)
- `knowledge/variables/` (8 Contract-First DRY variables bound via OKF `resource:` fragments, `status: draft`)
- `knowledge/rules/` (2 data-quality & territorial-coverage rules, `status: draft`)
- `knowledge/skills/` (`run-duckdb.md`, `status: draft`)
- `knowledge/computations/` (3 DuckDB `Attested Computation` concepts)
- `knowledge/metrics/` (`bolivia-science-kpis.md`)
- `knowledge/attesters/` (`sql_equality.py` + `index.md`)
- `knowledge/.odkn/{access,policy}/` (Layer 2 & Layer 3 sidecars for all 18 data/service concepts)

After running this script, run:
  odkn schema-index knowledge
  odkn profile knowledge
  (and generate knowledge/.odkn/manifest.json)
"""

from __future__ import annotations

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
LEGACY_DATASETS_DIR = REPO_ROOT / "datasets"

GENERATED_AT = "2026-12-24T23:30:00Z"
HARVEST_AT = "2026-11-29T17:28:29Z"
CORE_AT = "2026-11-29T16:00:00Z"
AGENT_BY = "antigravity/ciencia-odkn-builder-0.2"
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
        "version": "1.1.0",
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


def _load_existing_fields(slug: str) -> list[dict[str, Any]]:
    for candidate in (
        KNOWLEDGE_DIR / "datasets" / slug / "datapackage.yaml",
        LEGACY_DATASETS_DIR / slug / "datapackage.yaml",
    ):
        if candidate.exists():
            dp = yaml.safe_load(candidate.read_text(encoding="utf-8"))
            resources = dp.get("resources", [])
            if resources and "schema" in resources[0]:
                return list(resources[0]["schema"].get("fields", []))
    raise FileNotFoundError(f"Could not find existing datapackage fields for {slug}")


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

    dataset_fields = {
        slug: _load_existing_fields(slug)
        for slug in (
            "bolivia-annual",
            "bolivia-science-works",
            "bolivia-institutions",
            "bolivia-collaborations",
            "bolivia-topics",
        )
    }

    if KNOWLEDGE_DIR.exists():
        shutil.rmtree(KNOWLEDGE_DIR)
    KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Root index.md & log.md
    _write_frontmatter_md(
        KNOWLEDGE_DIR / "index.md",
        {
            "okf_version": "0.3",
            "title": "Ciencia Abierta Bolivia — Paquete de Conocimiento ODKN",
            "description": "Paquete autocontenido ODKN v0.4 / OKF v0.3 de producción científica boliviana con datasets tabulares, servicios bibliográficos OpenAPI, clasificaciones controladas, crosswalk XKOS hacia INE-DPA, variables DRY y cómputos atestiguados en DuckDB.",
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
                },
            },
        },
        """# Ciencia Abierta Bolivia — Paquete de Conocimiento ODKN

Paquete reproducible y autocontenido conforme a **OKF v0.3** y **ODKN v0.4** para analítica bibliométrica de Bolivia, diseñado para interoperar offline con el DataMesh boliviano (`datos-bo/ine-dpa`).

## Navegación del paquete

- [Conceptos de dominio (`concepts/`, 4)](./concepts/index.md)
- [Conjuntos de datos (`datasets/`, 5)](./datasets/index.md)
- [Servicios bibliográficos (`services/`, 8)](./services/index.md)
- [Clasificaciones controladas (`classifications/`, 4)](./classifications/index.md)
- [Correspondencias XKOS (`crosswalks/`, 1)](./crosswalks/index.md)
- [Variables Contract-First (`variables/`, 8)](./variables/index.md)
- [Reglas de calidad y gobernanza (`rules/`, 3)](./rules/index.md)
- [Cómputos atestiguados (`computations/`, 3)](./computations/index.md)
- [Métricas del observatorio (`metrics/`, 1)](./metrics/index.md)
- [Guías de ejecución (`skills/`, 1)](./skills/index.md)
- [Atestiguadores deterministas (`attesters/`, 1)](./attesters/index.md)
- [Bitácora de cambios (`log.md`)](./log.md)""",
    )

    _write_lf(
        KNOWLEDGE_DIR / "log.md",
        """# Bitácora de cambios — Ciencia Abierta Bolivia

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
            ],
            """# Institución de Investigación

Entidad organizacional con afiliación académica o técnica en Bolivia, identificada mediante su identificador OpenAlex y su registro ROR cuando está disponible.

- [Dataset de instituciones](../datasets/bolivia-institutions.md)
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
            ],
            """# Publicación Científica

Unidad bibliográfica básica del corpus nacional, armonizada entre fuentes abiertas (OpenAlex, arXiv, Crossref, Europe PMC, SciELO y Semantic Scholar) siguiendo la regla de deduplicación federada.

- [Dataset de publicaciones](../datasets/bolivia-science-works.md)
- [Clasificación de tipos de obra](../classifications/work-type.md)
- [Regla de deduplicación](../rules/deduplicacion-federada.md)""",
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

    # 3. Rules (3, Tier 2 -> status: draft)
    _write_lf(
        KNOWLEDGE_DIR / "rules" / "index.md",
        """# Reglas de calidad y gobernanza

- [Cobertura territorial nacional y cuarentena `1:0`](./cobertura-territorial-nacional.md)
- [Cuarentena de homónimo institucional UNANDES (`I4210143738`)](./cuarentena-homonimo-unandes.md)
- [Deduplicación federada de publicaciones](./deduplicacion-federada.md)""",
    )
    _write_frontmatter_md(
        KNOWLEDGE_DIR / "rules" / "cuarentena-homonimo-unandes.md",
        {
            "type": "Rule",
            "title": "Regla de cuarentena por homonimia institucional UNANDES (I4210143738)",
            "description": "Documenta la exclusión auditable hacia cuarentena del identificador OpenAlex I4210143738 (Universidad de Los Andes, La Paz) debido a colisión homónima con Universidad de los Andes en Colombia, Venezuela y Chile.",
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
                    {"predicate": "skos:related", "path": "/datasets/bolivia-institutions.md"},
                    {"predicate": "skos:related", "path": "/datasets/bolivia-science-works.md"},
                    {"predicate": "skos:related", "path": "/concepts/research-institution.md"},
                ],
            },
        },
        """# Regla de cuarentena por homonimia institucional UNANDES (`I4210143738`)

## Hallazgo de auditoría

El algoritmo de desambiguación de afiliaciones de OpenAlex asigna al identificador boliviano `I4210143738` (`Universidad de Los Andes`, La Paz, ROR `https://ror.org/04pqpvr75`) miles de publicaciones pertenecientes en realidad a instituciones homónimas en **Colombia** (Bogotá), **Venezuela** (Mérida) y **Chile** (Santiago).

## Acción normativa (cero descartes silenciosos)

1. **Directorio institucional**[^bolivia-inst-dp-q]: Se retira `I4210143738` de `bolivia_institutions` y se preserva íntegro en `data/processed/quarantine/homonym_unandes_institutions.csv`, re-enumerando las 24 instituciones verificadas restantes (`1`–`24`).
2. **Corpus de publicaciones**[^bolivia-works-dp-q]: Las 12 publicaciones cuya afiliación principal es `"Universidad de Los Andes"` junto a países `CO`, `VE` o `CL` se preservan en `data/processed/quarantine/homonym_unandes_works.csv`, dejando 168 publicaciones verificadas en `bolivia_works`.
3. **Reincorporación futura**: Solo podrá reincorporarse producción de UNANDES Bolivia tras desambiguación explícita por ciudad (`La Paz`, Bolivia) y revisión humana.""",
    )
    _write_frontmatter_md(
        KNOWLEDGE_DIR / "rules" / "cobertura-territorial-nacional.md",
        {
            "type": "Rule",
            "title": "Regla de cobertura territorial nacional y cuarentena 1:0",
            "description": "Define el tratamiento obligatorio de registros con etiqueta nacional 'Bolivia' como correspondencia 1:0 y la representación explícita de departamentos con cero instituciones registradas (Tarija 06 y Pando 09).",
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

Esta regla gobierna la vinculación departamental de los datasets `bolivia_works`[^bolivia-works-dp] y `bolivia_institutions`[^bolivia-inst-dp] frente a los códigos oficiales INE-DPA (`01` a `09`).

## Reglas normativas

1. **Preservación de agregados nacionales (`1:0`)**: Las 168 filas verificadas de `bolivia_works` registran el literal `"Bolivia"` en `department` porque la afiliación de cosecha corresponde al nivel país. Nunca debe forzarse a un departamento específico ni descartarse con un `INNER JOIN`; debe resolverse mediante la entrada `1:0` del crosswalk [ciencia-departamentos-a-ine-dpa](../crosswalks/ciencia-departamentos-a-ine-dpa.md) y conservarse explícitamente en `LEFT JOIN`.
2. **Representación explícita de ceros territoriales**: El directorio de 24 instituciones verificadas (`bolivia_institutions`) cubre 7 departamentos (`La Paz`, `Cochabamba`, `Santa Cruz`, `Chuquisaca`, `Oruro`, `Beni`, `Potosí`). Los departamentos `06` (`Tarija`) y `09` (`Pando`) deben mantenerse explícitamente en la [clasificación departamental](../classifications/bolivia-departments.md) y en las visualizaciones territoriales con conteo `0`.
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
                ],
            },
        },
        """# Regla de deduplicación federada de publicaciones

## Criterio determinista

Cuando el motor de búsqueda federada[^federated-openapi] integra resultados de OpenAlex[^openalex-openapi], arXiv, Crossref, Semantic Scholar, Europe PMC y SciELO:

1. **Clave primaria de fusión**: Se normaliza el DOI en minúsculas sin prefijo `https://doi.org/`.
2. **Claves secundarias**: En ausencia de DOI se emplea `arxiv_id` normalizado (sin sufijo de versión), luego `pmid` y finalmente el par `(título normalizado, año)`.
3. **Cero descartes silenciosos**: La columna `sources` conserva todas las fuentes que confirmaron la obra y `source` indica la fuente primaria de mayor riqueza bibliométrica.""",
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
                    {"predicate": "skos:related", "path": "/rules/cobertura-territorial-nacional.md"},
                ],
            },
        },
        """# Ejecución reproducible de cómputos en DuckDB

## Procedimiento

1. Abrir una conexión DuckDB aislada en memoria (`:memory:`).
2. Cargar las distribuciones locales de `datasets/<slug>/bolivia_*.parquet` (o `.csv`), empleando `all_varchar=true` al unir con clasificaciones o crosswalks con códigos de cero inicial (`01`..`09`).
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

    # 6. Datasets (5 self-contained datasets: CSV + Parquet + datapackage.yaml + .md)
    datasets_spec = [
        (
            "bolivia-annual",
            "bolivia_annual",
            "Serie anual de producción científica de Bolivia (2010–2026)",
            "Serie temporal anual con totales de publicaciones, acceso abierto, citas, colaboración internacional e instituciones activas en Bolivia.",
            ["bolivia", "annual", "time-series", "open-science", "TLP:CLEAR"],
            {"pref_label": {"es": "Serie anual científica de Bolivia", "en": "Bolivia annual scientific production"}},
            {"start": "2010-01-01", "end": "2026-12-31", "accrual_periodicity": "P1W"},
            [
                {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                {"predicate": "dcat:theme", "path": "/concepts/scientific-publication.md"},
                {"predicate": "dcat:theme", "path": "/concepts/open-access.md"},
                {"predicate": "skos:relatedMatch", "ref": "wd:Q750"},
            ],
            """# Serie anual de producción científica de Bolivia (2010–2026)

Serie agregada anual del sistema científico boliviano entre 2010 y 2026, respaldada por su contrato Frictionless[^dp-bolivia-annual]. Sirve de fuente directa para el cómputo atestiguado de [producción anual](../computations/annual-production-bo.md) y los [indicadores clave](../metrics/bolivia-science-kpis.md).

- Variables asociadas: [`oa_rate`](../variables/oa-rate.md), [`intl_collab_rate`](../variables/intl-collab-rate.md)""",
        ),
        (
            "bolivia-science-works",
            "bolivia_works",
            "Corpus de publicaciones científicas de Bolivia (2000–2026)",
            "Registro bibliográfico de 168 publicaciones científicas verificadas con afiliación boliviana armonizadas entre OpenAlex y arXiv, tras cuarentena de 12 homónimos de UNANDES.",
            ["bolivia", "publications", "open-access", "bibliography", "TLP:CLEAR"],
            {"pref_label": {"es": "Publicaciones científicas de Bolivia", "en": "Bolivia scholarly publications corpus"}},
            {"start": "2000-11-13", "end": "2026-12-01", "accrual_periodicity": "P1W"},
            [
                {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                {"predicate": "dcat:theme", "path": "/concepts/scientific-publication.md"},
                {"predicate": "dcat:theme", "path": "/concepts/open-access.md"},
                {"predicate": "skos:related", "path": "/rules/cobertura-territorial-nacional.md"},
                {"predicate": "skos:related", "path": "/rules/cuarentena-homonimo-unandes.md"},
                {"predicate": "skos:related", "path": "/rules/deduplicacion-federada.md"},
                {"predicate": "skos:relatedMatch", "ref": "wd:Q591041"},
            ],
            """# Corpus de publicaciones científicas de Bolivia (2000–2026)

Base curada de 168 publicaciones verificadas con afiliación boliviana documentadas mediante contrato Frictionless[^dp-bolivia-science-works] (12 registros homónimos de Universidad de los Andes Colombia/Venezuela/Chile fueron aislados conforme a la [regla de cuarentena UNANDES](../rules/cuarentena-homonimo-unandes.md)). Los valores de `department` registran el literal nacional `"Bolivia"` y se vinculan con `1:0` explícito mediante la [regla de cobertura territorial](../rules/cobertura-territorial-nacional.md).

- Variables asociadas: [`oa_status`](../variables/oa-status.md), [`work_type`](../variables/work-type.md), [`cited_by_count`](../variables/cited-by-count.md)""",
        ),
        (
            "bolivia-institutions",
            "bolivia_institutions",
            "Directorio y desempeño de instituciones científicas de Bolivia",
            "Indicadores bibliométricos de 24 universidades, centros y repositorios bolivianos verificados con identificador ROR, departamento, producción, acceso abierto, citas e índice h estimado.",
            ["bolivia", "institutions", "universities", "ror", "TLP:CLEAR"],
            {"pref_label": {"es": "Instituciones científicas de Bolivia", "en": "Bolivia research institutions"}},
            {"start": "2010-01-01", "end": "2026-12-01", "accrual_periodicity": "P1W"},
            [
                {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                {"predicate": "dcat:theme", "path": "/concepts/research-institution.md"},
                {"predicate": "skos:related", "path": "/crosswalks/ciencia-departamentos-a-ine-dpa.md"},
                {"predicate": "skos:related", "path": "/rules/cuarentena-homonimo-unandes.md"},
                {"predicate": "skos:relatedMatch", "ref": "wd:Q31855"},
            ],
            """# Directorio y desempeño de instituciones científicas de Bolivia

Cubre 24 instituciones bolivianas verificadas en 7 departamentos activos (`La Paz`, `Cochabamba`, `Santa Cruz`, `Chuquisaca`, `Oruro`, `Beni`, `Potosí`), documentadas con su contrato Frictionless[^dp-bolivia-institutions]. La exclusión auditable del homónimo `I4210143738` (UNANDES) se documenta en [cuarentena-homonimo-unandes](../rules/cuarentena-homonimo-unandes.md), y la cobertura frente a los 9 departamentos INE-DPA (incluyendo `Tarija` y `Pando` con conteo `0`) en el [crosswalk departamental](../crosswalks/ciencia-departamentos-a-ine-dpa.md).

- Variables asociadas: [`department`](../variables/department.md), [`institution_type`](../variables/institution-type.md), [`h_index_est`](../variables/h-index-est.md)""",
        ),
        (
            "bolivia-collaborations",
            "bolivia_collaborations",
            "Red de colaboración científica internacional de Bolivia",
            "Principales 20 países socios en coautorías científicas con instituciones bolivianas, desagregados por región, volumen compartido, acceso abierto, citas y disciplina principal.",
            ["bolivia", "collaboration", "international", "coauthorship", "TLP:CLEAR"],
            {"pref_label": {"es": "Colaboración internacional de Bolivia", "en": "Bolivia international scientific collaborations"}},
            {"start": "2010-01-01", "end": "2026-12-01", "accrual_periodicity": "P1W"},
            [
                {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                {"predicate": "dcat:theme", "path": "/concepts/scientific-publication.md"},
                {"predicate": "skos:relatedMatch", "ref": "wd:Q750"},
            ],
            """# Red de colaboración científica internacional de Bolivia

Resume los 20 países con mayor número de publicaciones conjuntas con afiliaciones bolivianas, descrito por su contrato Frictionless[^dp-bolivia-collaborations]. Alimenta el cómputo atestiguado de [colaboración internacional](../computations/international-collab-bo.md).""",
        ),
        (
            "bolivia-topics",
            "bolivia_topics",
            "Disciplinas y áreas temáticas de la ciencia en Bolivia",
            "Distribución de las 15 principales áreas científicas de la producción boliviana con volumen de obras, tasa de acceso abierto, impacto por citas y crecimiento 2015–2025.",
            ["bolivia", "topics", "disciplines", "bibliometrics", "TLP:CLEAR"],
            {"pref_label": {"es": "Disciplinas científicas de Bolivia", "en": "Bolivia scientific disciplines"}},
            {"start": "2010-01-01", "end": "2026-12-01", "accrual_periodicity": "P1W"},
            [
                {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                {"predicate": "dcat:theme", "path": "/concepts/scientific-publication.md"},
                {"predicate": "skos:relatedMatch", "ref": "wd:Q11862829"},
            ],
            """# Disciplinas y áreas temáticas de la ciencia en Bolivia

Consolida las 15 áreas temáticas principales de la producción científica boliviana bajo contrato Frictionless[^dp-bolivia-topics], permitiendo comparar especialización disciplinaria, acceso abierto y dinámica de crecimiento.""",
        ),
    ]

    _write_lf(
        KNOWLEDGE_DIR / "datasets" / "index.md",
        """# Conjuntos de datos

- [Serie anual de producción científica de Bolivia (2010–2026)](./bolivia-annual.md)
- [Corpus de publicaciones científicas de Bolivia (2000–2026)](./bolivia-science-works.md)
- [Directorio y desempeño de instituciones científicas de Bolivia](./bolivia-institutions.md)
- [Red de colaboración científica internacional de Bolivia](./bolivia-collaborations.md)
- [Disciplinas y áreas temáticas de la ciencia en Bolivia](./bolivia-topics.md)""",
    )

    for slug, stem, title, desc, tags, labels, temporal, relations, body in datasets_spec:
        ds_dir = KNOWLEDGE_DIR / "datasets" / slug
        csv_dst = ds_dir / f"{stem}.csv"
        pq_dst = ds_dir / f"{stem}.parquet"
        _copy_file(PROCESSED_DIR / "datasets" / f"{stem}.csv", csv_dst)
        _copy_file(PROCESSED_DIR / "datasets" / f"{stem}.parquet", pq_dst)

        dp_path = ds_dir / "datapackage.yaml"
        dp_data = _build_datapackage(
            name=slug,
            title=title,
            description=desc,
            csv_filename=f"{stem}.csv",
            parquet_filename=f"{stem}.parquet",
            resource_stem=stem,
            fields=dataset_fields[slug],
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
                "status": "stable",
                "generated": {"by": "process:bolivia-science-harvester", "at": HARVEST_AT},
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
                    "lineage": [
                        {
                            "relation": "prov:wasGeneratedBy",
                            "ref": "https://github.com/andres-chirinos/ciencia/blob/main/scripts/harvest_bolivia.py",
                            "engine": "python",
                            "job": "harvest_bolivia",
                        },
                        {
                            "relation": "prov:wasDerivedFrom",
                            "path": "/services/openalex.md",
                        },
                    ],
                    "relations": relations,
                },
            },
            body,
        )

        # Layer 2 access & Layer 3 policy
        _write_json(
            KNOWLEDGE_DIR / ".odkn" / "access" / "datasets" / f"{slug}.access.json",
            {
                "schema_version": "0.4",
                "concept_id": f"datasets/{slug}",
                "resources": [
                    {
                        "id": f"{slug}-csv",
                        "access_kind": "tabular-descriptor",
                        "distribution_ref": f"datasets/{slug}/{stem}.csv",
                        "contract_ref": f"datasets/{slug}/datapackage.yaml",
                        "connector_id": "duckdb-tabular",
                        "max_bytes_hint": 52428800,
                    }
                ],
            },
        )
        _write_json(
            KNOWLEDGE_DIR / ".odkn" / "policy" / "datasets" / f"{slug}.policy.json",
            {
                "schema_version": "0.3",
                "concept_id": f"datasets/{slug}",
                "authoritative": False,
                "access_tier_hint": "L0",
                "client_guardrails": {
                    "allow_external_llm_context": True,
                    "has_personal_data": False,
                },
            },
        )

    # 7. Classifications (4, Tier 2 -> status: draft)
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

Incluye la totalidad de los 9 departamentos de Bolivia conforme a la División Político-Administrativa del INE (`01` Chuquisaca a `09` Pando), empaquetada en su contrato Frictionless[^dp-bolivia-departments]. Permite preservar explícitamente el conteo `0` en `Tarija` (`06`) y `Pando` (`09`) para el [directorio de instituciones](../datasets/bolivia-institutions.md).""",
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
    ]

    _write_lf(
        KNOWLEDGE_DIR / "classifications" / "index.md",
        """# Clasificaciones controladas

- [Departamentos de Bolivia (INE-DPA 01–09)](./bolivia-departments.md)
- [Modalidades de acceso abierto](./oa-status.md)
- [Tipos de institución científica](./institution-type.md)
- [Tipos de publicación científica](./work-type.md)""",
    )

    for slug, stem, title, desc, tags, labels, relations, fields, body in classifications_spec:
        c_dir = KNOWLEDGE_DIR / "classifications" / slug
        csv_dst = c_dir / f"{stem}.csv"
        pq_dst = c_dir / f"{stem}.parquet"
        _copy_file(PROCESSED_DIR / "classifications" / f"{stem}.csv", csv_dst)
        _copy_file(PROCESSED_DIR / "classifications" / f"{stem}.parquet", pq_dst)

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

        _write_json(
            KNOWLEDGE_DIR / ".odkn" / "access" / "classifications" / f"{slug}.access.json",
            {
                "schema_version": "0.4",
                "concept_id": f"classifications/{slug}",
                "resources": [
                    {
                        "id": f"{slug}-csv",
                        "access_kind": "tabular-descriptor",
                        "distribution_ref": f"classifications/{slug}/{stem}.csv",
                        "contract_ref": f"classifications/{slug}/datapackage.yaml",
                        "connector_id": "duckdb-tabular",
                        "max_bytes_hint": 1048576,
                    }
                ],
            },
        )
        _write_json(
            KNOWLEDGE_DIR / ".odkn" / "policy" / "classifications" / f"{slug}.policy.json",
            {
                "schema_version": "0.3",
                "concept_id": f"classifications/{slug}",
                "authoritative": False,
                "access_tier_hint": "L0",
                "client_guardrails": {
                    "allow_external_llm_context": True,
                    "has_personal_data": False,
                },
            },
        )

    # 8. Crosswalk (1, Tier 2 -> status: draft)
    cw_slug = "ciencia-departamentos-a-ine-dpa"
    cw_stem = "ciencia_departamentos_a_ine_dpa"
    cw_dir = KNOWLEDGE_DIR / "crosswalks" / cw_slug
    cw_csv = cw_dir / f"{cw_stem}.csv"
    cw_pq = cw_dir / f"{cw_stem}.parquet"
    _copy_file(PROCESSED_DIR / "crosswalks" / f"{cw_stem}.csv", cw_csv)
    _copy_file(PROCESSED_DIR / "crosswalks" / f"{cw_stem}.parquet", cw_pq)

    cw_dp = cw_dir / "datapackage.yaml"
    _write_yaml(
        cw_dp,
        _build_datapackage(
            name=cw_slug,
            title="Crosswalk: Departamentos Ciencia Bolivia -> INE-DPA (01-09)",
            description="Correspondencia XKOS determinista (9 1:1 y 1 1:0) entre etiquetas departamentales del observatorio de ciencia y códigos oficiales INE-DPA.",
            csv_filename=f"{cw_stem}.csv",
            parquet_filename=f"{cw_stem}.parquet",
            resource_stem=cw_stem,
            fields=[
                {"name": "source_code", "type": "string", "title": "Etiqueta fuente"},
                {"name": "target_code", "type": "string", "title": "Código oficial INE-DPA"},
                {"name": "valid_from", "type": "date", "title": "Inicio de vigencia"},
                {"name": "valid_to", "type": "string", "title": "Fin de vigencia"},
                {"name": "cardinality", "type": "string", "title": "Cardinalidad XKOS"},
                {"name": "rule_ref", "type": "string", "title": "Regla normativa de respaldo"},
            ],
        ),
    )

    _write_lf(
        KNOWLEDGE_DIR / "crosswalks" / "index.md",
        """# Correspondencias XKOS

- [Departamentos Ciencia Bolivia -> INE-DPA (01–09)](./ciencia-departamentos-a-ine-dpa.md)""",
    )
    _write_frontmatter_md(
        KNOWLEDGE_DIR / "crosswalks" / f"{cw_slug}.md",
        {
            "type": "Crosswalk",
            "title": "Crosswalk: Departamentos Ciencia Bolivia -> INE-DPA (01–09)",
            "description": "Correspondencia determinista (9 entradas 1:1 y 1 entrada 1:0) entre las etiquetas departamentales del observatorio científico y los códigos oficiales INE-DPA 01–09.",
            "resource": f"/crosswalks/{cw_slug}/{cw_stem}.csv",
            "tags": ["crosswalk", "xkos", "ine-dpa", "departamentos", "TLP:CLEAR"],
            "status": "draft",
            "generated": {"by": AGENT_BY, "at": GENERATED_AT},
            "sources": [
                {
                    "id": "dp-cw-ine-dpa",
                    "resource": f"/crosswalks/{cw_slug}/datapackage.yaml",
                    "title": "Contrato Frictionless del crosswalk departamental INE-DPA",
                }
            ],
            "x-odkn": {
                "labels": {
                    "pref_label": {
                        "es": "Correspondencia Departamentos -> INE-DPA",
                        "en": "Bolivia departments to INE-DPA crosswalk",
                    }
                },
                "metadata": [
                    {
                        "standard": "datapackage/2.0",
                        "path": f"/crosswalks/{cw_slug}/datapackage.yaml",
                        "sha256": _sha256(cw_dp),
                        "license": "CC-BY-4.0",
                        "publisher": {"name": "Ciencia Abierta Bolivia"},
                    }
                ],
                "contracts": [
                    {
                        "standard": "tableschema/datapackage",
                        "path": f"/crosswalks/{cw_slug}/datapackage.yaml",
                        "sha256": _sha256(cw_dp),
                        "format": "yaml",
                    }
                ],
                "distributions": [
                    {
                        "path": f"/crosswalks/{cw_slug}/{cw_stem}.csv",
                        "sha256": _sha256(cw_csv),
                        "media_type": "text/csv",
                        "format": "csv",
                        "byte_size": cw_csv.stat().st_size,
                    },
                    {
                        "path": f"/crosswalks/{cw_slug}/{cw_stem}.parquet",
                        "sha256": _sha256(cw_pq),
                        "media_type": "application/vnd.apache.parquet",
                        "format": "parquet",
                        "byte_size": cw_pq.stat().st_size,
                    },
                ],
                "lineage": [
                    {"relation": "prov:used", "path": "/datasets/bolivia-institutions.md"},
                    {"relation": "prov:used", "path": "/datasets/bolivia-science-works.md"},
                    {"relation": "prov:used", "path": "/classifications/bolivia-departments.md"},
                    {"relation": "prov:used", "ref": "ine-dpa:departamentos"},
                ],
                "relations": [
                    {"predicate": "dct:conformsTo", "ref": "ine-dpa:departamentos"},
                    {"predicate": "skos:related", "path": "/rules/cobertura-territorial-nacional.md"},
                ],
            },
        },
        """# Crosswalk: Departamentos Ciencia Bolivia -> INE-DPA (01–09)

Formaliza la correspondencia auditable[^dp-cw-ine-dpa] entre las etiquetas territoriales usadas en [instituciones](../datasets/bolivia-institutions.md) y [publicaciones](../datasets/bolivia-science-works.md) frente a los códigos oficiales `01`–`09` de `datos-bo/ine-dpa`.

- **9 entradas `1:1`**: los 9 departamentos oficiales (`Chuquisaca` `01` a `Pando` `09`).
- **1 entrada `1:0`**: el agregado nacional `"Bolivia"` de `bolivia_works` (180 filas), referenciando normativamente [cobertura-territorial-nacional](../rules/cobertura-territorial-nacional.md).""",
    )

    _write_json(
        KNOWLEDGE_DIR / ".odkn" / "access" / "crosswalks" / f"{cw_slug}.access.json",
        {
            "schema_version": "0.4",
            "concept_id": f"crosswalks/{cw_slug}",
            "resources": [
                {
                    "id": f"{cw_slug}-csv",
                    "access_kind": "tabular-descriptor",
                    "distribution_ref": f"crosswalks/{cw_slug}/{cw_stem}.csv",
                    "contract_ref": f"crosswalks/{cw_slug}/datapackage.yaml",
                    "connector_id": "duckdb-tabular",
                    "max_bytes_hint": 1048576,
                }
            ],
        },
    )
    _write_json(
        KNOWLEDGE_DIR / ".odkn" / "policy" / "crosswalks" / f"{cw_slug}.policy.json",
        {
            "schema_version": "0.3",
            "concept_id": f"crosswalks/{cw_slug}",
            "authoritative": False,
            "access_tier_hint": "L0",
            "client_guardrails": {
                "allow_external_llm_context": True,
                "has_personal_data": False,
            },
        },
    )

    # 9. Services (8 API endpoints moved from connectors/ -> services/)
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
                        {"predicate": "skos:exactMatch", "ref": wd_ref},
                    ],
                },
            },
            f"""# {title}

{desc} La especificación de contrato OpenAPI 3.1 reside en `./{slug}/openapi.yaml` y su documentación de referencia está registrada en `{docs_title}`[^{src_id}].

- Concepto relacionado: [Publicación Científica](../concepts/scientific-publication.md)""",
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

    # 10. Variables (8 Contract-First DRY variables, Tier 2 -> status: draft)
    variables_spec = [
        (
            "department",
            "Departamento de afiliación institucional",
            "Nombre del departamento de Bolivia asociado a una institución científica (`bolivia_institutions`) o nivel agregado nacional (`Bolivia` en `bolivia_works`, tratado como 1:0).",
            "/datasets/bolivia-institutions/datapackage.yaml#bolivia_institutions_csv/department",
            ["variable", "geography", "ine-dpa", "TLP:CLEAR"],
            {"pref_label": {"es": "Departamento", "en": "Department"}},
            [
                {"predicate": "skos:closeMatch", "path": "/classifications/bolivia-departments.md"},
                {"predicate": "skos:related", "path": "/crosswalks/ciencia-departamentos-a-ine-dpa.md"},
                {"predicate": "skos:related", "path": "/rules/cobertura-territorial-nacional.md"},
            ],
            "dp-inst-dept",
            "/datasets/bolivia-institutions/datapackage.yaml",
            "Contrato Frictionless de instituciones de Bolivia",
            """# Departamento de afiliación institucional

Variable territorial vinculada al campo `department` del contrato de instituciones[^dp-inst-dept]. En `bolivia_institutions` cubre 7 de los 9 departamentos INE-DPA (`Tarija` y `Pando` tienen conteo `0`), mientras que en `bolivia_works` contiene el agregado nacional `"Bolivia"` que se resuelve explícitamente como `1:0` vía [ciencia-departamentos-a-ine-dpa](../crosswalks/ciencia-departamentos-a-ine-dpa.md).

## Advertencias de uso

Usar `LEFT JOIN` contra el [crosswalk departamental](../crosswalks/ciencia-departamentos-a-ine-dpa.md) y consultar la [regla de cobertura territorial](../rules/cobertura-territorial-nacional.md) antes de agrupar por departamento.""",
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

    # 11. Computations (3 Attested Computation concepts)
    computations_spec = [
        (
            "annual-production-bo",
            "Producción científica anual de Bolivia",
            "Consulta SQL sancionada en DuckDB para obtener la evolución anual de publicaciones, acceso abierto, citas y colaboración internacional de Bolivia.",
            ["computation", "duckdb", "annual", "bolivia", "TLP:CLEAR"],
            [
                {"name": "year_from", "type": "integer", "required": False},
                {"name": "year_to", "type": "integer", "required": False},
            ],
            "bolivia-annual-table",
            "/datasets/bolivia-annual/bolivia_annual.csv",
            "Serie anual de producción científica de Bolivia",
            "/datasets/bolivia-annual.md",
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
            "Ranking de instituciones científicas de Bolivia",
            "Consulta SQL sancionada en DuckDB para ordenar instituciones bolivianas por volumen de publicaciones, citas, acceso abierto e índice h estimado.",
            ["computation", "duckdb", "institutions", "bolivia", "TLP:CLEAR"],
            [
                {"name": "limit", "type": "integer", "required": False},
            ],
            "bolivia-institutions-table",
            "/datasets/bolivia-institutions/bolivia_institutions.csv",
            "Directorio de instituciones científicas de Bolivia",
            "/datasets/bolivia-institutions.md",
            """SELECT
  rank,
  institution_id,
  name,
  short_name,
  department,
  institution_type,
  works_count,
  oa_works_count,
  oa_rate,
  cited_by_count,
  avg_citations,
  h_index_est,
  top_discipline
FROM institutions
ORDER BY works_count DESC
LIMIT @limit""",
        ),
        (
            "international-collab-bo",
            "Colaboración científica internacional de Bolivia",
            "Consulta SQL sancionada en DuckDB para resumir coautorías internacionales de Bolivia por país socio, región y participación porcentual.",
            ["computation", "duckdb", "collaboration", "bolivia", "TLP:CLEAR"],
            [
                {"name": "limit", "type": "integer", "required": False},
            ],
            "bolivia-collaborations-table",
            "/datasets/bolivia-collaborations/bolivia_collaborations.csv",
            "Red de colaboración internacional de Bolivia",
            "/datasets/bolivia-collaborations.md",
            """SELECT
  country_code,
  country_name,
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
    ]

    _write_lf(
        KNOWLEDGE_DIR / "computations" / "index.md",
        """# Cómputos atestiguados

- [Producción científica anual de Bolivia](./annual-production-bo.md)
- [Ranking de instituciones científicas de Bolivia](./institution-ranking-bo.md)
- [Colaboración científica internacional de Bolivia](./international-collab-bo.md)""",
    )
    for slug, title, desc, tags, params, src_id, src_res, src_title, ds_path, sql_block in computations_spec:
        _write_frontmatter_md(
            KNOWLEDGE_DIR / "computations" / f"{slug}.md",
            {
                "type": "Attested Computation",
                "title": title,
                "description": desc,
                "tags": tags,
                "status": "stable",
                "runtime": "duckdb",
                "parameters": params,
                "executor": {
                    "resource": "/skills/run-duckdb.md",
                    "receipt": ["executed_sql", "row_count", "columns"],
                },
                "attester": {"resource": "/attesters/sql_equality.py"},
                "generated": {"by": "biblio-okf/0.1.0", "at": HARVEST_AT},
                "sources": [{"id": src_id, "resource": src_res, "title": src_title}],
                "x-odkn": {
                    "labels": {"pref_label": {"es": title, "en": slug}},
                    "lineage": [{"relation": "prov:used", "path": ds_path}],
                    "relations": [{"predicate": "dct:spatial", "path": "/concepts/bolivia.md"}],
                },
            },
            f"""# {title}

Consulta sancionada sobre `{src_title}`[^{src_id}], ejecutada en DuckDB conforme a la [guía de ejecución](../skills/run-duckdb.md) y verificable mediante `/attesters/sql_equality.py`.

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
            "description": "Conjunto de indicadores bibliométricos nacionales de Bolivia: publicaciones totales, tasa de acceso abierto, promedio de citas, instituciones activas y colaboración internacional.",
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
                ],
                "relations": [
                    {"predicate": "dct:spatial", "path": "/concepts/bolivia.md"},
                    {"predicate": "dcat:theme", "path": "/concepts/open-access.md"},
                ],
            },
        },
        """# Indicadores clave de Ciencia Abierta Bolivia

Consolida las métricas principales del sistema científico boliviano a partir de los tres cómputos atestiguados del paquete:

- **Producción anual y acceso abierto**: derivado del [cómputo anual](../computations/annual-production-bo.md)[^comp-annual].
- **Desempeño institucional y cobertura departamental**: derivado del [ranking de instituciones](../computations/institution-ranking-bo.md)[^comp-inst].
- **Coautoría y redes externas**: derivado del [cómputo de colaboración internacional](../computations/international-collab-bo.md)[^comp-collab].""",
    )


if __name__ == "__main__":
    build_knowledge()
    print(f"Built self-contained ODKN knowledge package at {KNOWLEDGE_DIR}")
