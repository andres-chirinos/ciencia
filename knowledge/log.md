# Bitácora de cambios — Ciencia Abierta Bolivia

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

- Publicación inicial del catálogo federado de ciencia abierta de Bolivia con cosecha OpenAlex + arXiv (2010–2026), instituciones bolivianas, 20 países socios y 15 disciplinas científicas.
