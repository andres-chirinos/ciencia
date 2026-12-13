# Catálogo de Datasets de Ciencia Abierta — Bolivia

Directorio de datasets tabulares curados bajo el estándar **ODKN v0.4 (OKF v0.3)** y contratos **Frictionless Data Package (`datapackage/2.0` / `tableschema/datapackage`)**, generados por `scripts/harvest_bolivia.py` a partir de OpenAlex, SciELO Bolivia, arXiv, Crossref y Europe PMC.

## Datasets Disponibles

| Dataset | Descripción | Esquema Frictionless | Distribución CSV |
| :--- | :--- | :--- | :--- |
| [Publicaciones Científicas de Bolivia](bolivia-science-works.md) | Corpus de artículos, preprints y revisiones con afiliación boliviana (2000–2026), métricas de citas, DOI y acceso abierto. | [datapackage.yaml](bolivia-science-works/datapackage.yaml) | `data/bolivia_works.csv` |
| [Instituciones Académicas y Científicas de Bolivia](bolivia-institutions.md) | Ranking e indicadores de universidades, institutos y centros de investigación bolivianos con identificadores ROR y departamento. | [datapackage.yaml](bolivia-institutions/datapackage.yaml) | `data/bolivia_institutions.csv` |
| [Colaboraciones Científicas Internacionales de Bolivia](bolivia-collaborations.md) | Países y regiones socias en coautoría científica internacional con Bolivia, volumen compartido e impacto por citaciones. | [datapackage.yaml](bolivia-collaborations/datapackage.yaml) | `data/bolivia_collaborations.csv` |
| [Disciplinas y Áreas Temáticas de la Ciencia en Bolivia](bolivia-topics.md) | Distribución disciplinar de la producción científica boliviana, tasas de acceso abierto y crecimiento 2015–2025. | [datapackage.yaml](bolivia-topics/datapackage.yaml) | `data/bolivia_topics.csv` |
| [Serie Anual de Producción Científica de Bolivia (2010–2026)](bolivia-annual.md) | Serie temporal anual de publicaciones, acceso abierto, citas, colaboración internacional e instituciones activas en Bolivia. | [datapackage.yaml](bolivia-annual/datapackage.yaml) | `data/bolivia_annual.csv` |

## Acceso y Gobernanza (Capas 2 y 3 ODKN)

Cada dataset declara descriptores de acceso tabular en `.odkn/access/datasets/` (`tabular-descriptor`, conector `duckdb-tabular`) y metadatos de gobernanza `L0` / `TLP:CLEAR` en `.odkn/policy/datasets/`.
