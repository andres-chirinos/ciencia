---
type: Reference
title: "Ciencia Abierta Bolivia — Repositorio ODKN"
description: "Documentación principal del observatorio y catálogo federado de ciencia abierta de Bolivia en formato ODKN v0.4 / OKF v0.3."
tags:
  - documentation
  - odkn
  - bolivia
  - open-science
  - "TLP:CLEAR"
status: stable
---

# Observatorio de Ciencia Abierta — Bolivia (`biblio-okf`)

Catálogo federado y observatorio reproducible construido bajo **ODKN v0.4** sobre **Open Knowledge Format (OKF v0.3)** (alineado con [andres-chirinos/odkn](https://github.com/andres-chirinos/odkn)). Integra consulta bibliográfica multi-fuente en 7 bases científicas abiertas, analítica de producción científica nacional de Bolivia (`country_code:BO`), contratos verificables, cómputos atestados en DuckDB, servidores **MCP (Model Context Protocol)** y explorador web estático **Astro 5 + Observable JS**.

---

## Arquitectura del Espacio de Datos ODKN v0.4 / OKF v0.3

El repositorio implementa la arquitectura de **tres capas** de ODKN sobre un bundle OKF v0.3 limpio y verificable de forma 100% offline:

1. **Capa 1 — Conocimiento y Contratos (Markdown + `x-odkn`)**:
   - Manifiesto raíz en [`index.md`](index.md) (`okf_version: "0.3"`, `license: "CC-BY-4.0"`, bloque `x-odkn` con `base_uri`, `tlp_ceiling: TLP:CLEAR`, prefijos CURIE y `trust_policy: gradual`).
   - Entidades tipadas con tipos canónicos OKF/ODKN: `Concept` (`concepts/`), `Dataset` (`datasets/`), `API Endpoint` (`connectors/`), `Attested Computation` (`computations/`), `Metric` (`metrics/`) y verificadores determinísticos (`attesters/`).
   - Contratos locales con integridad verificada por `sha256` (`datapackage/2.0`, `tableschema/datapackage`, `openapi/3.1.0`), cobertura temporal y espacial WGS84 (`x-odkn.coverage`), linaje `prov:*` y relaciones semánticas `skos:*` / `dct:*` / `wd:*`.
2. **Capa 2 — Descriptores de Acceso Ejecutable (`.odkn/access/`)**:
   - Sidecars JSON (`schema_version: "0.4"`) que separan el acceso técnico de la semántica: `tabular-descriptor` para los 5 datasets CSV en DuckDB, `data-service` para los 7 conectores HTTP OpenAPI 3.1 y `api-stream` para el orquestador federado.
3. **Capa 3 — Gobernanza, Deriva y Descubrimiento (`.odkn/policy/`, `.odkn/drift/`, `.odkn/manifest.json`)**:
   - Políticas no autoritativas en `.odkn/policy/` (`schema_version: "0.3"`, `authoritative: false`, nivel `L0`, guardrails para contexto LLM y datos personales).
   - Perfiles observados de deriva generados offline por `odkn profile` en `.odkn/drift/` sin mutar los archivos Markdown de Capa 1.
   - Índice de descubrimiento `.odkn/manifest.json` publicado en web como alias RFC 8615 en `/.well-known/odkn.json`.

### Estructura del Repositorio

```text
├── .gitattributes                            # Reglas LF obligatorias para hashes estables y firmas DSSE
├── index.md                                  # Manifiesto raíz OKF v0.3 + sobre x-odkn
├── log.md                                    # Bitácora cronológica sin frontmatter (más reciente primero)
├── llms.txt                                  # Índice ligero de descubrimiento para agentes LLM
├── mcp_config.example.json                   # Configuración MCP portable (odkn-native + biblio-odkn-python)
├── viz.html                                  # Grafo interactivo Cytoscape.js del catálogo ODKN
├── .odkn/
│   ├── manifest.json                         # Manifiesto unificado de sidecars Capa 2 / Capa 3
│   ├── access/                               # Descriptores Capa 2 (datasets/*.access.json, connectors/*.access.json)
│   ├── policy/                               # Guardrails Capa 3 (datasets/*.policy.json, connectors/*.policy.json)
│   └── drift/                                # Perfiles observados de tablas CSV (odkn profile)
├── concepts/                                 # 4 nodos Concept (SKOS / Wikidata: Q750, Q591041, Q232932, Q31855)
├── connectors/                               # 8 nodos API Endpoint + contratos OpenAPI 3.1 (openapi.yaml)
├── datasets/                                 # 5 nodos Dataset + Frictionless datapackage.yaml (incluye bolivia-annual.md)
├── computations/                             # 3 nodos Attested Computation (SQL DuckDB sancionado)
├── metrics/                                  # Indicadores KPI vinculados a los cómputos atestados
├── attesters/                                # Verificador determinístico de recibos SQL (sql_equality.py)
├── data/                                     # 5 tablas CSV, dashboard_summary.json y manifest_hashes.json
├── scripts/
│   ├── harvest_bolivia.py                    # Cosechador nacional (auto | live | baseline)
│   ├── biblio_cli.py                         # CLI compartido con registro de procedencia JSONL
│   ├── sync_pages_assets.py                  # Sincronizador de catálogo ODKN, /.well-known/odkn.json y datos
│   └── run_*.py                              # 8 wrappers CLI para conectores bibliográficos
├── src/biblio_okf/
│   ├── models.py                             # Work, Researcher, SearchResponse (+ BibTeX / ODKN Markdown)
│   ├── cache.py                              # Caché JSON en .datamesh/cache/biblio/ + respaldo offline
│   ├── connectors/                           # Clientes HTTP reales (OpenAlex, arXiv, Crossref, S2, EuropePMC, SciELO, ORCID)
│   ├── federated.py                          # Búsqueda paralela ThreadPoolExecutor y deduplicación
│   ├── bolivia_analytics.py                  # Motor analítico DuckDB in-memory con compuerta SQL solo lectura
│   ├── okf_exporter.py                       # Exportación de resultados a bundles OKF v0.3 / ODKN v0.4
│   └── mcp_server.py                         # Servidor MCP JSON-RPC 2.0 (odkn://bolivia-science/*, /.well-known/odkn.json)
├── dashboard/
│   ├── package.json / astro.config.mjs       # Proyecto estático Astro 5 + Observable Plot + D3
│   ├── src/                                  # Layouts, celdas OJS, estilos editoriales y 5 rutas
│   ├── public/                               # Activos estáticos (odkn_catalog.json, .well-known/odkn.json, CSVs, viz.html)
│   └── server.py                             # Servidor FastAPI + uvicorn (API REST + Astro dist + /viz.html)
└── tests/                                    # Suite offline determinista con pytest
```

---

## Los 7 Conectores Bibliográficos + Búsqueda Federada

Todos los conectores heredan de `BibliographicConnector` (`src/biblio_okf/connectors/base.py`), aplican validación estricta de esquemas URL `http`/`https`, protección XXE en análisis XML (`parse_xml_safe`), reintentos con backoff ante respuestas `429`/`5xx` e inyección de `httpx.Client` para pruebas deterministas:

| Conector | Fuente / Endpoint | Especialidad | Script CLI |
| --- | --- | --- | --- |
| **OpenAlex** | `https://api.openalex.org/works` | Catálogo global abierto, reconstrucción de resúmenes invertidos, ROR y `country_code:BO` | `scripts/run_openalex.py` |
| **arXiv** | `https://export.arxiv.org/api/query` | Preprints de física, astronomía, matemáticas y computación (Atom XML) | `scripts/run_arxiv.py` |
| **Crossref** | `https://api.crossref.org/works` | Resolución de DOIs, licencias, editoriales y conteo de citas | `scripts/run_crossref.py` |
| **Semantic Scholar** | `https://api.semanticscholar.org/graph/v1/` | Grafo de citas, resúmenes TLDR y enlaces `openAccessPdf` | `scripts/run_semantic_scholar.py` |
| **Europe PMC** | `https://www.ebi.ac.uk/europepmc/webservices/rest/search` | Biomedicina, salud pública y medicina tropical (PMID/PMCID/DOI) | `scripts/run_europepmc.py` |
| **SciELO** | `https://search.scielo.org/` / OpenAlex fallback | Revistas científicas latinoamericanas y colección SciELO Bolivia | `scripts/run_scielo.py` |
| **ORCID** | `https://pub.orcid.org/v3.0/expanded-search/` | Directorio abierto de investigadores y afiliaciones (`country:BO`) | `scripts/run_orcid.py` |
| **Federated Search** | Orquestador `FederatedSearcher` | Consulta paralela (`ThreadPoolExecutor`) y deduplicación por DOI → arXiv ID → título+año | `scripts/run_federated.py` |

Ejemplo de ejecución CLI offline y exportación:

```bash
PYTHONPATH=src python3 scripts/run_federated.py --query "litio bolivia" --limit 5 --offline --format json
PYTHONPATH=src python3 scripts/run_openalex.py --query "chagas bolivia" --open-access --offline --format odkn
```

---

## Cosechador Nacional de Bolivia y Analítica DuckDB

El cosechador `scripts/harvest_bolivia.py` genera los 5 datasets nacionales (`bolivia_annual`, `bolivia_works`, `bolivia_institutions`, `bolivia_collaborations`, `bolivia_topics`) en formato **CSV** (y Parquet local), junto con `data/dashboard_summary.json` y `data/manifest_hashes.json`:

- `--mode auto`: intenta consulta en vivo a OpenAlex (`authorships.institutions.country_code:BO`) con timeout corto y, si no hay conectividad, construye de forma determinista el conjunto curado nacional (`baseline_curated`) con instituciones reales de Bolivia (UMSA, UMSS, UAGRM, UCB San Pablo, UPB, UTO, USFX, UAJMS, EMI, INLASA, FAN, etc.), identificadores ROR, departamentos, serie `2010–2026`, áreas temáticas, países socios y obras multi-fuente.
- `--mode live`: exige conectividad con la API de OpenAlex.
- `--mode baseline`: genera directamente el dataset curado sin red.

```bash
python3 scripts/harvest_bolivia.py --mode auto --out-dir data
```

El motor `BoliviaScienceAnalytics` (`src/biblio_okf/bolivia_analytics.py`) carga estas tablas en DuckDB en memoria, deshabilita el acceso externo (`SET enable_external_access = false`) y expone consultas parametrizadas más una compuerta SQL estricta de solo lectura (`SELECT` / `WITH` únicamente), respaldadas por los 3 cómputos atestados en [`computations/index.md`](computations/index.md) y el atestador determinístico `attesters/sql_equality.py`.

---

## SDK Python, CLI ODKN y Servidores MCP

### Instalación local del proyecto y de la CLI `odkn`

```bash
python3 -m pip install -e ".[dev]"
python3 -m pip install "git+https://github.com/andres-chirinos/odkn.git#subdirectory=usecases/odkn/python"
```

### Modos MCP (Model Context Protocol)

El proyecto ofrece **dos servidores MCP complementarios** definidos de forma portable en [`mcp_config.example.json`](mcp_config.example.json):

1. **Servidor MCP Nativo ODKN (`odkn mcp serve`)**:
   Expone el catálogo ODKN, metadatos Capa 1 y sidecars Capa 2/3 directamente desde el bundle:

   ```bash
   odkn mcp serve --bundle .
   ```

2. **Servidor MCP Python Independiente (`biblio_okf.mcp_server`)**:
   Implementación pura en Python (JSON-RPC 2.0, `protocolVersion: "2025-03-26"`, sin SDK externo) con **11 herramientas**, descubrimiento en `GET /.well-known/odkn.json` (con alias compatible `/.well-known/okf.json`), recursos canónicos `odkn://bolivia-science/*` (con alias `okf://bolivia-science/*`) y prompts analíticos:

   - **Transporte `stdio`** (para clientes locales):
     ```bash
     PYTHONPATH=src python3 -m biblio_okf.mcp_server --transport stdio
     ```
   - **Transporte Streamable HTTP**:
     ```bash
     PYTHONPATH=src python3 -m biblio_okf.mcp_server --transport http --host 127.0.0.1 --port 8081
     ```

---

## Explorador Astro 5 + Observable JS (`dashboard/`)

El frontend **Ciencia Bolivia** está construido con **Astro 5** y celdas interactivas **Observable JS (`@observablehq/plot` + `d3`)** empaquetadas localmente en `dashboard/dist/` (cero peticiones a CDN externos, tipografía editorial sobre papel cálido `#fcfbf9` y acento `#0f766e`).

### Iniciar el Servidor FastAPI + Explorador

```bash
PYTHONPATH=src python3 dashboard/server.py --port 8080
```

Rutas disponibles:
1. **`/` (`Panorama`)**: indicadores nacionales, celdas OJS reactivas (**Producción anual** con rango de años y serie **Acceso abierto**, **Áreas temáticas**, **Cobertura**) y lista filtrable **Obras recientes**.
2. **`/instituciones` (`Instituciones`)**: gráfico de barras OJS y tabla analítica filtrable por departamento/texto con enlaces ROR.
3. **`/colaboracion` (`Colaboración`)**: gráficos OJS de países socios y distribución por regiones, más tabla comparativa de socios externos.
4. **`/buscador` (`Buscador`)**: búsqueda bibliográfica federada en las 7 bases de datos con filtros (`country=BO`, `oa_only`, `offline`, rango de años), consulta CORS a OpenAlex en modo estático con respaldo local y copia directa en **BibTeX** y **ODKN / OKF Markdown**.
5. **`/catalogo` (`Catálogo`)**: grafo semántico embebido (`/viz.html`), tablas del catálogo ODKN (`API Endpoint`, `Dataset`, capas `.odkn/access/` y `.odkn/policy/`), comandos CLI (`odkn validate`, `odkn profile`, `odkn mcp serve`) y configuración **Acceso MCP**.

### Recompilar el Bundle Estático Astro

> Nota ODKN: `odkn validate .` recorre el árbol de archivos del repositorio. Mantenga `dashboard/node_modules/` fuera del bundle tras compilar (o elimínelo después de `npm run build`).

```bash
python3 scripts/sync_pages_assets.py
cd dashboard
npm ci --no-audit --no-fund
ASTRO_TELEMETRY_DISABLED=1 npm run build
rm -rf node_modules
```

---

## Despliegue en GitHub Pages (`https://andres-chirinos.github.io/ciencia/`)

Los workflows de GitHub Actions publican el explorador estático Astro + OJS, `viz.html`, `llms.txt`, `/.well-known/odkn.json`, los catálogos JSON y los datasets CSV sin backend:

- **Workflow de despliegue**: `.github/workflows/deploy-pages.yml` (en `push` a `main`, manual vía `workflow_dispatch` con opción `refresh_data`, y semanalmente los lunes para refrescar OpenAlex).
- **Workflow de CI**: `.github/workflows/ci.yml` (`ruff`, validación estricta `odkn validate`, sincronización estática, build Astro dual en `/ciencia/` y `/`, y `pytest`).
- **URL base configurada**: `ASTRO_SITE=https://andres-chirinos.github.io` y `ASTRO_BASE=/ciencia/` (sobrescribible con las variables `PAGES_SITE` y `PAGES_BASE` en *Settings → Variables → Actions*).

---

## Comandos de Validación y Verificación

```bash
# 1. Validación estricta ODKN v0.4 / OKF v0.3 (debe devolver [] con código de salida 0)
odkn validate . --strict --check-crosswalk --json

# 2. Perfilado offline de deriva de tablas CSV hacia .odkn/drift/
odkn profile .

# 3. Servidor MCP nativo ODKN sobre el bundle actual
odkn mcp serve --bundle .

# 4. Suite completa de pruebas unitarias e integración (100% offline)
PYTHONPATH=src pytest -v

# 5. Verificación de estilo con Ruff
ruff check src scripts tests dashboard/server.py attesters

# 6. Sincronización y compilación estática Astro + Observable JS
python3 scripts/sync_pages_assets.py
cd dashboard && ASTRO_TELEMETRY_DISABLED=1 npm run build
```
