---
type: Dataset
title: "Serie Anual de Producción Científica de Bolivia (2010–2026)"
description: "Serie temporal anual agregada de la producción científica de Bolivia entre 2010 y 2026, incluyendo volumen total de publicaciones, obras en acceso abierto y cerrado, tasa OA (%), citas totales y promedio, colaboración internacional e instituciones activas."
resource: "/data/bolivia_annual.csv"
tags:
  - bolivia
  - annual-trends
  - open-access
  - bibliometrics
  - time-series
  - "TLP:CLEAR"
status: stable
generated:
  by: "process:bolivia-science-harvester"
  at: "2026-11-29T17:28:29Z"
sources:
  - id: dp-annual
    resource: "/datasets/bolivia-annual/datapackage.yaml"
    title: "Data Package de la Serie Anual de Producción Científica de Bolivia"
x-odkn:
  labels:
    pref_label:
      es: "Serie Anual de Producción Científica de Bolivia"
      en: "Bolivia Annual Scientific Production Series"
    alt_label:
      es:
        - "Evolución anual de la ciencia boliviana"
        - "Tendencias anuales de publicaciones de Bolivia"
      en:
        - "Bolivia Annual Bibliometric Trends"
  coverage:
    temporal:
      start: "2010-01-01"
      end: "2026-12-31"
      accrual_periodicity: "P1W"
    spatial_bbox: [-69.64, -22.90, -57.45, -9.67]
  metadata:
    - standard: "datapackage/2.0"
      path: "/datasets/bolivia-annual/datapackage.yaml"
      sha256: "6592a1077aef144c608698f3b475a620a439e845fb91fcda5969fb31b59840c2"
      license: "CC-BY-4.0"
      publisher:
        name: "Ciencia Abierta Bolivia"
  contracts:
    - standard: "tableschema/datapackage"
      path: "/datasets/bolivia-annual/datapackage.yaml"
      sha256: "6592a1077aef144c608698f3b475a620a439e845fb91fcda5969fb31b59840c2"
      format: "yaml"
  distributions:
    - path: "/data/bolivia_annual.csv"
      sha256: "35070cd7a51ce388c915137953483fdc23f4ba6f8a253415713bf8bdea8704d2"
      media_type: "text/csv"
      format: "csv"
      byte_size: 952
  lineage:
    - relation: "prov:wasGeneratedBy"
      path: "/scripts/harvest_bolivia.py"
      sha256: "b58401cbea13fbda0a2e44a6447cbf0ff5de2fbe0061ac47101624309708081a"
      engine: "python"
      job: "harvest_bolivia"
  relations:
    - predicate: "dct:spatial"
      path: "/concepts/bolivia.md"
    - predicate: "dcat:theme"
      path: "/concepts/scientific-publication.md"
    - predicate: "dcat:theme"
      path: "/concepts/open-access.md"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q591041"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q232932"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q750"
---

# Serie Anual de Producción Científica de Bolivia (2010–2026)

Consolida la evolución anual de la producción científica boliviana desde 2010 hasta 2026, reportando volumen total de publicaciones (`works_count`), desglose entre acceso abierto y cerrado (`oa_works_count`, `closed_works_count`, `oa_rate`), impacto por citas (`cited_by_count`, `avg_citations`), coautoría internacional (`intl_collab_works`, `intl_collab_rate`) e instituciones bolivianas activas.[^dp-annual]

## Contrato y Distribución

- **Contrato Frictionless:** [bolivia-annual/datapackage.yaml](bolivia-annual/datapackage.yaml) (`tableschema/datapackage`, 10 campos).
- **Distribución física:** `data/bolivia_annual.csv` (17 filas anuales, periodo `2010`–`2026`).
- **Motor analítico:** Vista DuckDB `annual` en `BoliviaScienceAnalytics`.

## Conceptos, Cómputos y Datasets Relacionados

- Conceptos semánticos: [Bolivia](../concepts/bolivia.md), [Publicación Científica](../concepts/scientific-publication.md), [Acceso Abierto](../concepts/open-access.md)
- Cómputo atestado: [Producción Científica Anual de Bolivia](../computations/annual-production-bo.md)
- Datasets relacionados: [Publicaciones Científicas de Bolivia](bolivia-science-works.md), [Instituciones Académicas y Científicas de Bolivia](bolivia-institutions.md), [Colaboraciones Científicas Internacionales de Bolivia](bolivia-collaborations.md), [Disciplinas y Áreas Temáticas de la Ciencia en Bolivia](bolivia-topics.md)

[^dp-annual]: Contrato Frictionless Data Package (`datasets/bolivia-annual/datapackage.yaml`) de las 10 columnas de `data/bolivia_annual.csv`.
