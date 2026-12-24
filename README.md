# Ciencia Abierta Bolivia

Observatorio ciudadano de producción científica boliviana compuesto por dos capas estrictamente separadas:

1. **Explorador web editorial (`dashboard/`)**: sitio estático **100 % offline-first** en Astro 5 + Observable Plot, diseñado con estética editorial minimalista (`portales.mp.gob.bo`), títulos de una sola palabra (`Resumen`, `Instituciones`, `Colaboración`, `Buscador`, `Datos`), mapa coroplético de los 9 departamentos de Bolivia y descarga directa de tablas sin exponer jerga técnica.
2. **Paquete de conocimiento abierto (`knowledge/`)**: bundle autocontenido **ODKN v0.4 / OKF v0.3** con 37 conceptos en Capa 1 (`concepts/`, `datasets/`, `services/`, `classifications/`, `crosswalks/`, `variables/`, `rules/`, `computations/`, `metrics/`, `skills/`), atestiguador SQL determinista (`attesters/sql_equality.py`), contratos Frictionless/OpenAPI, espejos CSV+Parquet y sidecars `.odkn/` (`access/`, `policy/`, `drift/`, `manifest.json`), listo para federar con `datos-bo/ine-dpa`.

---

## Estructura del repositorio

```text
ciencia/
├── .gitattributes                 # LF normativo para hashes y firmas Ed25519
├── .github/workflows/
│   ├── ci.yml                     # Ruff + ODKN strict/crosswalk/schema-index/pack + Astro + pytest
│   └── deploy-pages.yml           # GitHub Pages: sitio editorial + copia de knowledge/ en dist/knowledge
├── data/processed/
│   ├── datasets/                  # 5 datasets normalizados (CSV UTF-8 sin BOM LF + Parquet)
│   ├── classifications/           # 4 vocabularios controlados (departamentos INE-DPA 01–09, acceso abierto, tipos)
│   ├── crosswalks/                # ciencia_departamentos_a_ine_dpa (9 entradas 1:1 + "Bolivia" 1:0)
│   ├── dashboard_summary.json     # Resumen agregado con los 9 departamentos de Bolivia
│   └── reconciliation_report.json # Auditoría de paridad CSV↔Parquet y cero descartes silenciosos
├── knowledge/                     # Paquete ODKN v0.4 / OKF v0.3 autocontenido (base_uri: .../ciencia/knowledge/)
│   ├── index.md                   # Manifiesto de bundle OKF v0.3 + x-odkn (TLP:CLEAR, gradual)
│   ├── log.md                     # Bitácora sin frontmatter (más reciente primero)
│   ├── concepts/                  # 4 conceptos SKOS
│   ├── datasets/                  # 5 datasets con CSV + Parquet + datapackage.yaml
│   ├── services/                  # 8 servicios bibliográficos con OpenAPI 3.1
│   ├── classifications/           # 4 clasificaciones Tier 2 (status: draft)
│   ├── crosswalks/                # 1 crosswalk XKOS hacia datos-bo/ine-dpa (status: draft)
│   ├── variables/                 # 8 variables Contract-First DRY + index.md (odkn schema-index)
│   ├── rules/                     # 2 reglas normativas (cobertura territorial 1:0, deduplicación)
│   ├── computations/              # 3 cómputos atestiguados en DuckDB
│   ├── metrics/                   # 1 definición de indicadores nacionales
│   ├── skills/                    # Guía reproducible de ejecución en DuckDB
│   ├── attesters/                 # sql_equality.py determinista
│   └── .odkn/                     # Layer 2 access/, Layer 3 policy/, drift/, manifest.json
├── dashboard/                     # Explorador editorial Astro 5 + Observable Plot + FastAPI local
│   ├── src/                       # EditorialLayout, GlobalSearch <dialog>, mapa Bolivia, 5 páginas
│   ├── server.py                  # Servidor local (UI editorial, /api/* y /knowledge/ estático)
│   └── tests/test_explorer_minimal.py  # Verificación Playwright (Chromium desktop + mobile)
├── src/biblio_okf/                # SDK Python, analítica DuckDB, exportador ODKN y servidor MCP
├── scripts/                       # build_processed_data.py, build_knowledge_bundle.py, sync_pages_assets.py
└── tests/                         # Pruebas unitarias, integración, dashboard y conformidad ODKN
```

---

## Explorador web editorial

### Sincronización de datos y compilación local

El explorador lee `data/processed/` en modo **estrictamente solo lectura** hacia el directorio gitignorado `dashboard/public/data/`:

```bash
python3 scripts/sync_pages_assets.py
cd dashboard
npm ci
BASE_PATH="/" npm run build
cd ..
cp -R knowledge dashboard/dist/knowledge
```

### Vista previa local

```bash
PYTHONPATH=src python3 dashboard/server.py --host 127.0.0.1 --port 8080
```

- Sitio editorial: `http://127.0.0.1:8080/` (`/`, `/instituciones/`, `/colaboracion/`, `/buscador/`, `/datos/`)
- Paquete técnico para máquinas/agentes: `http://127.0.0.1:8080/knowledge/index.md`

### Verificación automatizada con Playwright

```bash
python3 dashboard/tests/test_explorer_minimal.py
```

Verifica HTTP 200 en las 5 rutas, 0 errores de consola/red externa, títulos de una sola palabra, 0 fugas de jerga técnica, mapa de los 9 departamentos de Bolivia, `<dialog>` de búsqueda, tablas ordenables accesibles y 0 desbordamiento horizontal en escritorio (`1440×900`) y móvil (`390×844`).

---

## Validación del paquete ODKN (`knowledge/`)

```bash
# Instalar CLI oficial de ODKN
pip install "git+https://github.com/andres-chirinos/odkn.git#subdirectory=usecases/odkn/python"

# Validación estricta ODKN + crosswalks
odkn validate knowledge --strict --check-crosswalk --json

# Verificar índice de variables Contract-First
odkn schema-index --check knowledge

# Actualizar perfiles de drift observados (sin modificar .md)
odkn profile knowledge

# Empaquetar bundle autocontenido
odkn pack knowledge -o /tmp/ciencia-knowledge.tar.gz

# Servidor MCP nativo de ODKN
odkn mcp serve --bundle knowledge
```

### Revisión humana de artefactos Tier 2

Los artefactos normativos añadidos en `knowledge/{classifications,crosswalks,variables,rules,skills}/` se generan con `status: draft` y **sin `verified[]`** respetando la frontera de confianza de agentes (`trust_policy: gradual`). Una vez revisados, pueden firmarse con `odkn sign`.

---

## Registro en `datos-bo/bundles.yaml`

Entrada lista para registrar este repositorio en el DataMesh federado de Bolivia ([andres-chirinos/datos-bo](https://github.com/andres-chirinos/datos-bo)):

```yaml
  - id: ciencia
    title: Observatorio de Ciencia Abierta de Bolivia
    repo: https://github.com/andres-chirinos/ciencia.git
    sha: "<commit-sha>"
    subpath: knowledge
    status: active
    max_size_mb: 50
    attributions:
      - name: OpenAlex / arXiv
        role: publisher
        uri: https://openalex.org/
      - name: Andres Chirinos
        role: curator
        uri: https://github.com/andres-chirinos/ciencia
    notes: Paquete ODKN v0.4 / OKF v0.3 de producción científica boliviana (2010–2026) con 5 datasets, 8 servicios OpenAPI, 4 clasificaciones, crosswalk XKOS hacia INE-DPA (con 1:0 explícito), 8 variables Contract-First y 3 cómputos atestiguados en DuckDB.
```

---

## Pruebas y calidad de código

```bash
ruff check src scripts tests dashboard/server.py knowledge/attesters
PYTHONPATH=src pytest -v
```
