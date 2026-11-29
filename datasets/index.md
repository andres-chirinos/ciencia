# Catálogo de Datasets de Ciencia Abierta — Bolivia

Directorio de datasets tabulares curados bajo el estándar **Open Knowledge Format (OKF v0.4.1)** y contratos **Frictionless DataPackage**, generados por `scripts/harvest_bolivia.py` a partir de OpenAlex, SciELO Bolivia, arXiv, Crossref y Europe PMC.

## Datasets Disponibles

| Dataset | Descripción | Esquema Frictionless | Distribuciones |
| :--- | :--- | :--- | :--- |
| [Publicaciones Científicas de Bolivia](bolivia-science-works.md) | Corpus de artículos, preprints y revisiones con afiliación boliviana (2010–2026), métricas de citas, DOI y acceso abierto. | [datapackage.yaml](bolivia-science-works/datapackage.yaml) | `../../data/bolivia_works.{parquet,csv}` |
| [Instituciones Científicas de Bolivia](bolivia-institutions.md) | Ranking e indicadores de universidades, institutos y centros de investigación bolivianos con identificadores ROR y departamento. | [datapackage.yaml](bolivia-institutions/datapackage.yaml) | `../../data/bolivia_institutions.{parquet,csv}` |
| [Colaboraciones Internacionales de Bolivia](bolivia-collaborations.md) | Países y regiones socias en coautoría científica internacional con Bolivia, volumen compartido e impacto por citaciones. | [datapackage.yaml](bolivia-collaborations/datapackage.yaml) | `../../data/bolivia_collaborations.{parquet,csv}` |
| [Disciplinas y Áreas Temáticas en Bolivia](bolivia-topics.md) | Distribución disciplinar de la producción científica boliviana, tasas de acceso abierto y crecimiento 2015–2025. | [datapackage.yaml](bolivia-topics/datapackage.yaml) | `../../data/bolivia_topics.{parquet,csv}` |

## Serie Anual Complementaria

Además de los cuatro nodos `dcat:Dataset` principales, el cosechador genera la serie temporal anual `data/bolivia_annual.{parquet,csv}` (2010–2026), el resumen precalculado `data/dashboard_summary.json` y el manifiesto criptográfico `data/manifest_hashes.json`.
