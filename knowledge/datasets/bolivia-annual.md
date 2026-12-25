---
type: Dataset
title: Serie anual de producción científica de Bolivia (2010–2026)
description: Serie temporal anual homonym-free con 19,975 publicaciones verificadas (2010–2026), 80.42%
  de acceso abierto, 360,141 citas y 48.54% de colaboración internacional.
resource: /datasets/bolivia-annual/bolivia_annual.csv
tags:
- bolivia
- annual
- time-series
- open-science
- TLP:CLEAR
status: stable
generated:
  by: process:bolivia-science-harvester
  at: '2026-12-25T01:37:20Z'
sources:
- id: dp-bolivia-annual
  resource: /datasets/bolivia-annual/datapackage.yaml
  title: Data Package Frictionless de Serie anual de producción científica de Bolivia (2010–2026)
x-odkn:
  labels:
    pref_label:
      es: Serie anual científica de Bolivia
      en: Bolivia annual scientific production
  coverage:
    temporal:
      start: '2010-01-01'
      end: '2026-12-31'
      accrual_periodicity: P1W
    spatial_bbox:
    - -69.64
    - -22.9
    - -57.45
    - -9.67
  metadata:
  - standard: datapackage/2.0
    path: /datasets/bolivia-annual/datapackage.yaml
    sha256: 79c9a6eaae492f26791db2414ce37b94ed0d3eee8f8108fc794f9957b5b44e8a
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /datasets/bolivia-annual/datapackage.yaml
    sha256: 79c9a6eaae492f26791db2414ce37b94ed0d3eee8f8108fc794f9957b5b44e8a
    format: yaml
  distributions:
  - path: /datasets/bolivia-annual/bolivia_annual.csv
    sha256: 69e9d5d4d2c8f66a64cae3336e50189341d03297f4250b6d609023ee3c80fd7b
    media_type: text/csv
    format: csv
    byte_size: 956
  - path: /datasets/bolivia-annual/bolivia_annual.parquet
    sha256: 0934fad760c2f91709ad040caeff1d79c2bc2e82999b4d51af7cfa949eca9d7a
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 7691
  lineage:
  - relation: prov:wasGeneratedBy
    ref: https://github.com/andres-chirinos/ciencia/blob/main/scripts/build_processed_data.py
    engine: python
    job: build_processed_data
  - relation: prov:wasDerivedFrom
    path: /services/openalex.md
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
  - predicate: dcat:theme
    path: /concepts/scientific-publication.md
  - predicate: dcat:theme
    path: /concepts/open-access.md
  - predicate: skos:relatedMatch
    ref: wd:Q750
---

# Serie anual de producción científica de Bolivia (2010–2026)

Serie agregada anual del sistema científico boliviano entre 2010 y 2026 (17 filas; 19,975 obras limpias, 80.42% en acceso abierto, 48.54% de colaboración internacional y 360,141 citas acumuladas), respaldada por su contrato Frictionless[^dp-bolivia-annual]. Sirve de fuente directa para el cómputo atestiguado de [producción anual](../computations/annual-production-bo.md) y los [indicadores clave](../metrics/bolivia-science-kpis.md).

- Variables asociadas: [`oa_rate`](../variables/oa-rate.md), [`intl_collab_rate`](../variables/intl-collab-rate.md)
