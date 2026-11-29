# Observatorio de Ciencia Abierta — Bolivia (`biblio-okf`)

Plataforma federada de **Open Knowledge Format (OKF v0.4.1)** para consulta bibliográfica multi-fuente, analítica de producción científica nacional de Bolivia (`country_code:BO`), cómputos atestados en DuckDB, servidor **MCP (Model Context Protocol)** dual y explorador web **Astro 5 + Observable JS**.

---

## Arquitectura General

```text
├── okf.yaml / index.md / llms.txt / log.md   # Manifiesto y catálogo OKF v0.4.1
├── concepts/                                 # Conceptos semánticos SKOS / Wikidata
├── connectors/                               # 8 nodos dcat:DataService (okf-cli + OpenAPI 3.1)
├── datasets/                                 # 4 nodos dcat:Dataset + datapackage.yaml (Frictionless)
├── computations/ & metrics/                  # Cómputos atestados DuckDB y KPIs nacionales
├── data/                                     # Tablas Parquet/CSV, dashboard_summary.json y hashes SHA-256
├── scripts/
│   ├── harvest_bolivia.py                    # Cosechador nacional (auto | live | baseline)
│   ├── biblio_cli.py                         # CLI compartido con registro de procedencia JSONL
│   └── run_*.py                              # 8 wrappers ejecutables para okf exec / okf serve
├── src/biblio_okf/
│   ├── models.py                             # Work, Researcher, SearchResponse (+ BibTeX / OKF Markdown)
│   ├── cache.py                              # Caché JSON en .datamesh/cache/biblio/ + respaldo offline
│   ├── connectors/                           # Clientes HTTP reales (OpenAlex, arXiv, Crossref, S2, EuropePMC, SciELO, ORCID)
│   ├── federated.py                          # Búsqueda paralela ThreadPoolExecutor y deduplicación
│   ├── bolivia_analytics.py                  # Motor analítico DuckDB in-memory con compuerta SQL solo lectura
│   ├── okf_exporter.py                       # Exportación de resultados a bundles OKF v0.4.1
│   └── mcp_server.py                         # Servidor MCP JSON-RPC 2.0 (stdio y Streamable HTTP)
├── dashboard/
│   ├── package.json / astro.config.mjs       # Proyecto estático Astro 5 + Observable Plot + D3
│   ├── src/
│   │   ├── layouts/BaseLayout.astro          # Encabezado institucional, 5 rutas, selector claro/oscuro
│   │   ├── components/OjsCell.astro          # Celdas reactivas Observable JS con toggle Código/Ocultar
│   │   ├── lib/ojs.ts                        # Runtime OJS sin CDN + carga dual (/api/summary -> snapshot)
│   │   ├── styles/theme.css                  # Diseño editorial minimalista (#fcfbf9 / #0f766e, cero pills)
│   │   └── pages/                            # Panorama, Instituciones, Colaboración, Buscador, Catálogo
│   ├── dist/                                 # Salida estática precompilada servida por FastAPI
│   └── server.py                             # Servidor FastAPI + uvicorn (API REST + Astro dist + /viz.html)
└── tests/                                    # Suite offline determinista con pytest
```

---

## Cumplimiento OKF v0.4.1

El repositorio implementa un bundle completo conforme con **Open Knowledge Format (OKF v0.4.1)**:

- **Manifiesto y Descubrimiento Progresivo**: `okf.yaml`, `index.md`, `llms.txt` (perfil ultraligero §14.6) y `log.md` (bitácora §9).
- **Anclas Semánticas SKOS / Wikidata**: Conceptos en `concepts/` (`bolivia.md` `wd:Q750`, `scientific-publication.md` `wd:Q591041`, `open-access.md` `wd:Q232932`, `research-institution.md` `wd:Q31855`).
- **Contratos Ejecutables (`dcat:DataService`)**: Cada archivo en `connectors/*.md` declara contratos `okf-cli` y `openapi` (`connectors/<slug>/openapi.yaml` y `owl-cli.yaml`), permitiendo validación, ejecución vía `okf exec` y proyección automática de herramientas `contract_*` vía `okf serve`.
- **Datasets Tabulares (`dcat:Dataset`)**: Los archivos en `datasets/*.md` enlazan paquetes Frictionless (`datasets/<slug>/datapackage.yaml`), unidades QUDT y hashes SHA-256 reales de linaje sobre `scripts/harvest_bolivia.py` en `data/manifest_hashes.json`.
- **Grafo Visual**: Generado en `viz.html` mediante `okf visualize -bundle . -out viz.html` y embebido en la vista **Catálogo** (`/catalogo`).

---

## Los 7 Conectores Bibliográficos + Búsqueda Federada

Todos los conectores heredan de `BibliographicConnector` (`src/biblio_okf/connectors/base.py`), aplican validación estricta de esquemas URL `http/https`, protección XXE en análisis XML (`parse_xml_safe`), reintentos con backoff ante respuestas `429/5xx` e inyección de `httpx.Client` para pruebas deterministas:

| Conector | Fuente / Endpoint | Especialidad | Script CLI (`okf-cli`) |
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
PYTHONPATH=src python3 scripts/run_openalex.py --query "chagas bolivia" --open-access --offline --format bibtex
```

---

## Cosechador Nacional de Bolivia (`harvest_bolivia.py`)

El cosechador `scripts/harvest_bolivia.py` genera los datasets nacionales en formatos **Parquet** y **CSV**, además del resumen precomputado `data/dashboard_summary.json` y `data/manifest_hashes.json`:

- `--mode auto`: intenta consulta en vivo a OpenAlex (`authorships.institutions.country_code:BO`) con timeout corto y, si no hay conectividad, construye de forma determinista el conjunto curado nacional (`baseline_curated`) con instituciones reales de Bolivia (UMSA, UMSS, UAGRM, UCB San Pablo, UPB, UTO, USFX, UAJMS, EMI, INLASA, FAN, etc.), identificadores ROR, departamentos, años `2010–2026`, áreas temáticas, países socios y obras multi-fuente.
- `--mode live`: exige conectividad con la API de OpenAlex.
- `--mode baseline`: genera directamente el dataset curado sin red.

```bash
python3 scripts/harvest_bolivia.py --mode auto --out-dir data
```

El motor `BoliviaScienceAnalytics` (`src/biblio_okf/bolivia_analytics.py`) carga estas tablas en DuckDB en memoria, deshabilita el acceso externo (`SET enable_external_access = false`) y expone consultas parametrizadas más una compuerta SQL estricta de solo lectura (`SELECT` / `WITH` únicamente).

---

## Modos MCP (Model Context Protocol)

El proyecto ofrece **dos modos complementarios** compatibles con `mcp_config.example.json` (Antigravity, Claude Desktop, Cursor):

### 1. Modo Nativo OKF (`okf serve`)

Proyecta automáticamente todos los contratos `okf-cli` declarados en `connectors/*.md` como herramientas MCP `contract_*` sobre Streamable HTTP:

```bash
/home/andreschirinos/Proyectos/open-knowledge-format/bin/okf serve -port 8080 -bundle .
```

Endpoints expuestos: `GET /health`, `GET /.well-known/okf.json`, `POST /mcp`.

### 2. Servidor MCP Python Independiente (`biblio_okf.mcp_server`)

Implementación pura en Python (JSON-RPC 2.0, `protocolVersion: "2025-03-26"`, sin SDK externo) con **11 herramientas**, recursos `okf://bolivia-science/*` y prompts analíticos:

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

El frontend **Ciencia Bolivia** está construido con **Astro 5** y celdas interactivas **Observable JS (`@observablehq/plot` + `d3`)** empaquetadas localmente en `dashboard/dist/` (cero peticiones a CDN externos, tipografía editorial sobre papel cálido `#fcfbf9` y acento `#0f766e`, sin cápsulas ni etiquetas decorativas).

### Iniciar el Servidor FastAPI + Explorador

```bash
PYTHONPATH=src python3 dashboard/server.py --port 8080
```

Abrir en el navegador: `http://127.0.0.1:8080`

Rutas disponibles:
1. **`/` (`Panorama`)**: 6 indicadores nacionales, celdas OJS reactivas (**Producción anual** con rango de años y serie **Acceso abierto**, **Áreas temáticas**, **Cobertura**) y lista filtrable **Obras recientes** con enlaces **DOI**, **OpenAlex**, **PDF**, **Google** y **Google Académico**.
2. **`/instituciones` (`Instituciones`)**: gráfico de barras OJS + **Tabla analítica** filtrable por departamento/texto y ordenable por publicaciones, citaciones y tasa de acceso abierto con enlaces ROR.
3. **`/colaboracion` (`Colaboración`)**: gráficos OJS de países socios y distribución por **Regiones**, más tabla comparativa **Socios externos**.
4. **`/buscador` (`Buscador`)**: búsqueda bibliográfica federada en las 7 bases de datos con filtros (`country=BO`, `oa_only`, `offline`, rango de años), botones externos **Google** y **Google Académico**, consulta CORS a OpenAlex en modo estático (si `Modo offline` está desmarcado) con respaldo local, resumen de deduplicación y copia directa en **BibTeX** y **OKF Markdown**.
5. **`/catalogo` (`Catálogo`)**: grafo semántico embebido (`/viz.html`), tablas de **Conectores OKF** (`dcat:DataService`) y **Conjuntos OKF** (`dcat:Dataset`), además de comandos CLI (`okf serve`, `okf exec`) y configuración **Acceso MCP**.

### Recompilar el Bundle Estático Astro

> Nota OKF v0.4.1: `okf validate .` recorre todos los subdirectorios visibles buscando nodos Markdown. Mantenga `dashboard/dist/` precompilado y sin `dashboard/node_modules/` dentro del bundle (o instale dependencias temporalmente fuera/en un directorio temporal y elimine `node_modules` tras compilar).

```bash
python3 scripts/sync_pages_assets.py
cd dashboard
npm install --no-audit --no-fund
ASTRO_TELEMETRY_DISABLED=1 npm run build
rm -rf node_modules
```

---

## Despliegue en GitHub Pages (`https://andres-chirinos.github.io/ciencia/`)

El repositorio incluye workflows de GitHub Actions listos para publicar el explorador estático Astro + OJS, el grafo `viz.html`, `llms.txt`, `/.well-known/okf.json` y los datos precalculados en **`https://andres-chirinos.github.io/ciencia/`** sin backend:

- **Workflow de despliegue**: `.github/workflows/deploy-pages.yml` (se ejecuta en cada `push` a `main`, manualmente vía `workflow_dispatch` con opción `refresh_data`, y semanalmente los lunes para refrescar OpenAlex).
- **Workflow de CI**: `.github/workflows/ci.yml` (lint `ruff`, sincronización estática, build Astro en `/ciencia/` y `/`, y `pytest`).
- **URL base configurada**: `ASTRO_SITE=https://andres-chirinos.github.io` y `ASTRO_BASE=/ciencia/` (sobrescribible vía variables de repositorio `PAGES_SITE` y `PAGES_BASE` en *Settings → Variables → Actions*).

### Pasos para activar en GitHub

1. Subir la rama `main` al repositorio `andres-chirinos/ciencia` (`git push -u origin main`).
2. En el repositorio ir a **Settings → Pages → Source** y seleccionar **GitHub Actions**.
3. Ejecutar o esperar el workflow **Deploy Astro Explorer to GitHub Pages**; una vez publicado, estará disponible en `https://andres-chirinos.github.io/ciencia/`.

Probar compilación para GitHub Pages en local:

```bash
python3 scripts/sync_pages_assets.py
cd dashboard && npm run build:pages
```

---

## Comandos de Verificación

```bash
# 1. Suite completa de pruebas unitarias e integración (100% offline)
PYTHONPATH=src pytest -v

# 2. Validación y auditoría del bundle OKF v0.4.1
/home/andreschirinos/Proyectos/open-knowledge-format/bin/okf validate .
/home/andreschirinos/Proyectos/open-knowledge-format/bin/okf audit .

# 3. Verificación de estilo (si ruff está instalado)
ruff check src scripts tests dashboard

# 4. Compilación estática Astro + Observable JS
cd dashboard && ASTRO_TELEMETRY_DISABLED=1 npm run build
```
