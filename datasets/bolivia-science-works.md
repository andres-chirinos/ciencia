---
type: Dataset
title: "Publicaciones Científicas de Bolivia (2000–2026)"
description: "Corpus bibliográfico tabular de publicaciones científicas con afiliación en instituciones de Bolivia (OpenAlex, SciELO, arXiv, Crossref y Europe PMC), incluyendo metadatos de acceso abierto, citaciones, disciplinas y coautoría internacional."
resource: "/data/bolivia_works.csv"
tags:
  - bolivia
  - openalex
  - scielo
  - arxiv
  - open-access
  - bibliometrics
  - "TLP:CLEAR"
status: stable
generated:
  by: "process:bolivia-science-harvester"
  at: "2026-11-29T17:28:29Z"
sources:
  - id: dp-works
    resource: "/datasets/bolivia-science-works/datapackage.yaml"
    title: "Data Package de Publicaciones Científicas de Bolivia"
x-odkn:
  labels:
    pref_label:
      es: "Publicaciones Científicas de Bolivia"
      en: "Bolivia Scientific Publications"
    alt_label:
      es:
        - "Corpus bibliográfico boliviano"
        - "Obras científicas de Bolivia"
      en:
        - "Bolivian Scholarly Works"
  coverage:
    temporal:
      start: "2000-11-13"
      end: "2026-12-01"
      accrual_periodicity: "P1W"
    spatial_bbox: [-69.64, -22.90, -57.45, -9.67]
  metadata:
    - standard: "datapackage/2.0"
      path: "/datasets/bolivia-science-works/datapackage.yaml"
      sha256: "10cf59348829254d6ee58f615e01575c746d70c04b06f49b4c2085569b801d69"
      license: "CC-BY-4.0"
      publisher:
        name: "Ciencia Abierta Bolivia"
  contracts:
    - standard: "tableschema/datapackage"
      path: "/datasets/bolivia-science-works/datapackage.yaml"
      sha256: "10cf59348829254d6ee58f615e01575c746d70c04b06f49b4c2085569b801d69"
      format: "yaml"
  distributions:
    - path: "/data/bolivia_works.csv"
      sha256: "958fdebee1dc10f5f4817917b81c952973a64f85bc1858a2ed9c2fc1b4842676"
      media_type: "text/csv"
      format: "csv"
      byte_size: 196751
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
      ref: "wd:Q13442814"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q750"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q232932"
---

# Publicaciones Científicas de Bolivia (2000–2026)

Este dataset reúne publicaciones científicas indexadas con al menos una afiliación institucional en Bolivia (`country_code: BO`). Incluye identificadores persistentes (`openalex_id`, `doi`, `arxiv_id`, `pmid`), resúmenes, autores, instituciones bolivianas y socias, departamento, tema principal, estado de acceso abierto y conteo de citas.[^dp-works]

## Contrato y Distribución

- **Contrato Frictionless:** [bolivia-science-works/datapackage.yaml](bolivia-science-works/datapackage.yaml) (`tableschema/datapackage`, 26 campos).
- **Distribución física:** `data/bolivia_works.csv` (180 registros, rango de publicación `2000-11-13` a `2026-12-01`).
- **Motor analítico:** `BoliviaScienceAnalytics` (`src/biblio_okf/bolivia_analytics.py`) vía vista en memoria `works`.

## Conceptos, Cómputos y Datasets Relacionados

- Conceptos semánticos: [Bolivia](../concepts/bolivia.md), [Publicación Científica](../concepts/scientific-publication.md), [Acceso Abierto](../concepts/open-access.md)
- Cómputo atestado: [Producción Científica Anual de Bolivia](../computations/annual-production-bo.md)
- Datasets hermanos: [Serie Anual de Producción Científica](bolivia-annual.md), [Instituciones Académicas y Científicas de Bolivia](bolivia-institutions.md), [Colaboraciones Científicas Internacionales de Bolivia](bolivia-collaborations.md), [Disciplinas y Áreas Temáticas de la Ciencia en Bolivia](bolivia-topics.md)

[^dp-works]: Contrato Frictionless Data Package (`datasets/bolivia-science-works/datapackage.yaml`) de las 26 columnas de `data/bolivia_works.csv`.
