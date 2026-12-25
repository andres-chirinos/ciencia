# Ciencia Abierta Bolivia

Observatorio ciudadano de producción científica boliviana compuesto por dos capas estrictamente separadas:

1. **Explorador web editorial (`dashboard/`)**: sitio estático **100 % offline-first** en Astro 5 + Observable Plot, diseñado con estética editorial minimalista (`portales.mp.gob.bo`), títulos de una sola palabra (`Resumen`, `Instituciones`, `Colaboración`, `Buscador`, `Datos`), mapa coroplético de los **9/9 departamentos de Bolivia** (**47** instituciones verificadas), perfiles institucionales interactivos (`<dialog>`), **505** publicaciones verificadas (**67.33 %** corroboradas en múltiples fuentes de 7 catálogos) y **8 pestañas temáticas públicas** en `/datos/` (`Publicaciones`, `Serie`, `Instituciones`, `Países`, `Disciplinas`, `Territorio`, `Especialidades`, `Fuentes`) con descarga directa sin exponer jerga técnica.
2. **Paquete de conocimiento abierto (`knowledge/`)**: bundle autocontenido **ODKN v0.4 / OKF v0.3** con **62 conceptos** en Capa 1 (`4` conceptos SKOS, `10` datasets, `8` servicios OpenAPI, `7` clasificaciones, `3` crosswalks XKOS, `14` variables Contract-First DRY, `7` reglas normativas, `7` cómputos atestiguados en DuckDB, `1` métrica y `1` skill), atestiguador SQL determinista (`attesters/sql_equality.py`), contratos Frictionless/OpenAPI, espejos CSV+Parquet y **28 pares de sidecars** `.odkn/` (`access/`, `policy/`) más **20 perfiles de drift** (`drift/`, `manifest.json`), listo para federar con `datos-bo/ine-dpa`.

---

## Cobertura verificada y auditoría forense

- **Instituciones verificadas:** **47** instituciones bolivianas distribuidas en los **9/9 departamentos** (`Chuquisaca`, `La Paz`, `Cochabamba`, `Oruro`, `Potosí`, `Tarija` incl. `UAJMS`, `Santa Cruz`, `Beni` y `Pando` incl. `UAP`), con tasas reales de acceso abierto, colaboración internacional y perfiles ORCID.
- **Cuarentena transparente (`data/processed/quarantine/`, cero descartes silenciosos):** **8** homónimos institucionales extranjeros (`homonym_institutions.csv`), **16** obras homónimas (`homonym_works.csv`) y **8** falsos positivos de arXiv por nombre de autora (`Bolivia Cuevas-Otahola` en `false_positive_arxiv_works.csv`).
- **Corpus multifuente verificado (`bolivia_works`):** **505** publicaciones deduplicadas con **340/505 (`67.33 %`)** corroboradas en `>= 2` fuentes entre **7 catálogos** (OpenAlex, Crossref, Europe PMC, SciELO Bolivia, arXiv, Semantic Scholar y ORCID); **341** atribuidas a los 9 departamentos y **164** con cobertura nacional explícita (`1:0` en `ciencia-departamentos-a-ine-dpa`).

---

## Estructura del repositorio

```text
ciencia/
├── .gitattributes                 # LF normativo para hashes y firmas Ed25519
├── .github/workflows/
│   ├── ci.yml                     # Ruff + ODKN strict/crosswalk/schema-index/pack + Astro + pytest
│   └── deploy-pages.yml           # GitHub Pages: sitio editorial + copia de knowledge/ en dist/knowledge
├── data/processed/
│   ├── datasets/                  # 10 datasets normalizados (5 base + 5 multidimensionales, CSV LF + Parquet)
│   ├── classifications/           # 7 vocabularios controlados (INE-DPA 01–09, fuentes, campos, regiones, OA, tipos)
│   ├── crosswalks/                # 3 crosswalks XKOS (INE-DPA, ROR, OpenAlex fields con 1:0 explícitos)
│   ├── quarantine/                # 8 homónimos institucionales + 16 obras homónimas + 8 FPs arXiv (0 descartes silenciosos)
│   ├── dashboard_summary.json     # Resumen agregado con los 9/9 departamentos, 47 instituciones y 505 obras
│   └── reconciliation_report.json # Auditoría de paridad CSV↔Parquet y cero descartes silenciosos
├── knowledge/                     # Paquete ODKN v0.4 / OKF v0.3 autocontenido (62 conceptos, base_uri: .../ciencia/knowledge/)
│   ├── index.md                   # Manifiesto de bundle OKF v0.3 + x-odkn (TLP:CLEAR, gradual)
│   ├── log.md                     # Bitácora sin frontmatter (más reciente primero)
│   ├── concepts/                  # 4 conceptos SKOS
│   ├── datasets/                  # 10 datasets con CSV + Parquet + datapackage.yaml
│   ├── services/                  # 8 servicios bibliográficos con OpenAPI 3.1
│   ├── classifications/           # 7 clasificaciones Tier 2 (status: draft)
│   ├── crosswalks/                # 3 crosswalks XKOS hacia datos-bo/ine-dpa, ROR y OpenAlex (status: draft)
│   ├── variables/                 # 14 variables Contract-First DRY + index.md (odkn schema-index)
│   ├── rules/                     # 7 reglas normativas (cuarentena homónimos, corroboración multifuente, 1:0, deduplicación)
│   ├── computations/              # 7 cómputos atestiguados en DuckDB
│   ├── metrics/                   # 1 definición de indicadores nacionales
│   ├── skills/                    # Guía reproducible de ejecución en DuckDB
│   ├── attesters/                 # sql_equality.py determinista
│   └── .odkn/                     # 28 pares Layer 2/3 (access/, policy/), 20 perfiles drift/, manifest.json (62)
├── dashboard/                     # Explorador editorial Astro 5 + Observable Plot + FastAPI local
│   ├── src/                       # EditorialLayout, GlobalSearch <dialog>, perfil institucional, mapa Bolivia, 5 páginas
│   ├── server.py                  # Servidor local (UI editorial, /api/* con 8 datasets públicos y /knowledge/ estático)
│   └── tests/test_explorer_minimal.py  # Verificación Playwright (Chromium desktop + mobile)
├── src/biblio_okf/                # SDK Python (7 conectores), analítica DuckDB (10 tablas), exportador ODKN y servidor MCP
├── scripts/                       # enrich_multisource_bolivia.py, build_processed_data.py, build_knowledge_bundle.py, sync_pages_assets.py
└── tests/                         # Pruebas unitarias, integración, MCP, dashboard y conformidad ODKN
```

---

## Explorador web editorial

### Sincronización de datos y compilación local

El explorador lee `data/processed/` en modo **estrictamente solo lectura** hacia el directorio gitignorado `dashboard/public/data/`, publicando **8 pestañas temáticas públicas** en `/datos/` (`Publicaciones`, `Serie`, `Instituciones`, `Países`, `Disciplinas`, `Territorio`, `Especialidades`, `Fuentes`) y excluyendo el registro forense `bolivia_institution_audit` de la interfaz ciudadana:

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

Verifica HTTP 200 en las 5 rutas, 0 errores de consola/red externa, títulos de una sola palabra (`nav`, `h1`, `h2`, `h3` y las 8 pestañas en `/datos/`), 0 fugas de jerga técnica, presencia de los 9/9 departamentos (incl. Tarija `UAJMS` y Pando `UAP`) y exclusión total de los homónimos en cuarentena, apertura/cierre de `<dialog>` de búsqueda global y de perfil institucional, filtros por URL en `/buscador/`, tablas ordenables accesibles y 0 desbordamiento horizontal en escritorio (`1440×900`) y móvil (`390×844`).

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

Los artefactos normativos añadidos en `knowledge/{classifications,crosswalks,variables,rules,skills}/` y los nuevos datasets multidimensionales se generan con `status: draft` y **sin `verified[]`** respetando la frontera de confianza de agentes (`trust_policy: gradual`). Una vez revisados, pueden firmarse con `odkn sign`.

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
      - name: OpenAlex / Crossref / Europe PMC / SciELO Bolivia / arXiv / Semantic Scholar / ORCID
        role: publisher
        uri: https://openalex.org/
      - name: Andres Chirinos
        role: curator
        uri: https://github.com/andres-chirinos/ciencia
    notes: Paquete ODKN v0.4 / OKF v0.3 de producción científica boliviana (2010–2026) con 62 conceptos (10 datasets con 47 instituciones en 9/9 departamentos y 505 obras multifuente con 67.33 % de corroboración, 8 servicios OpenAPI, 7 clasificaciones, 3 crosswalks XKOS hacia INE-DPA/ROR/OpenAlex con 1:0 explícitos, 14 variables Contract-First DRY, 7 reglas normativas, 7 cómputos atestiguados en DuckDB y 28 pares de sidecars).
```

---

## Pruebas y calidad de código

```bash
ruff check src scripts tests dashboard/server.py dashboard/tests/test_explorer_minimal.py knowledge/attesters
PYTHONPATH=src pytest -v
python3 dashboard/tests/test_explorer_minimal.py
```
