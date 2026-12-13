---
type: Dataset
title: "Colaboraciones Científicas Internacionales de Bolivia"
description: "Estadísticas de coautoría científica internacional entre instituciones de Bolivia y países socios, con impacto por citación, tasa de acceso abierto y distribución regional."
resource: "/data/bolivia_collaborations.csv"
tags:
  - bolivia
  - international-collaboration
  - coauthorship
  - openalex
  - science-diplomacy
  - "TLP:CLEAR"
status: stable
generated:
  by: "process:bolivia-science-harvester"
  at: "2026-11-29T17:28:29Z"
sources:
  - id: dp-collaborations
    resource: "/datasets/bolivia-collaborations/datapackage.yaml"
    title: "Data Package de Colaboraciones Científicas Internacionales de Bolivia"
x-odkn:
  labels:
    pref_label:
      es: "Colaboraciones Científicas Internacionales de Bolivia"
      en: "Bolivia International Scientific Collaborations"
    alt_label:
      es:
        - "Coautoría internacional de Bolivia"
      en:
        - "Bolivian International Co-authorship"
  coverage:
    temporal:
      start: "2010-01-01"
      end: "2026-12-31"
      accrual_periodicity: "P1W"
    spatial_bbox: [-69.64, -22.90, -57.45, -9.67]
  metadata:
    - standard: "datapackage/2.0"
      path: "/datasets/bolivia-collaborations/datapackage.yaml"
      sha256: "695e9f43dbb0406d42c8ab480c18ea0324e2aac0b6588d10cbfee0d824f32ce9"
      license: "CC-BY-4.0"
      publisher:
        name: "Ciencia Abierta Bolivia"
  contracts:
    - standard: "tableschema/datapackage"
      path: "/datasets/bolivia-collaborations/datapackage.yaml"
      sha256: "695e9f43dbb0406d42c8ab480c18ea0324e2aac0b6588d10cbfee0d824f32ce9"
      format: "yaml"
  distributions:
    - path: "/data/bolivia_collaborations.csv"
      sha256: "803c61fa2a89d6971f3e468244afa3dbd17aea8def9cf5cc08ca13f065420c7e"
      media_type: "text/csv"
      format: "csv"
      byte_size: 1904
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
    - predicate: "skos:relatedMatch"
      ref: "wd:Q336"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q750"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q6256"
---

# Colaboraciones Científicas Internacionales de Bolivia

Cuantifica las redes internacionales de coautoría de la ciencia boliviana por país socio y macro-región, permitiendo comparar tasas de acceso abierto y promedio de citas entre colaboraciones de América Latina, Europa, América del Norte y Asia-Pacífico.[^dp-collaborations]

## Contrato y Distribución

- **Contrato Frictionless:** [bolivia-collaborations/datapackage.yaml](bolivia-collaborations/datapackage.yaml) (`tableschema/datapackage`, 10 campos).
- **Distribución física:** `data/bolivia_collaborations.csv` (20 países socios).
- **Motor analítico:** Vista DuckDB `collaborations` en `BoliviaScienceAnalytics`.

## Conceptos, Cómputos y Datasets Relacionados

- Conceptos semánticos: [Bolivia](../concepts/bolivia.md), [Publicación Científica](../concepts/scientific-publication.md)
- Cómputo atestado: [Colaboración Científica Internacional de Bolivia](../computations/international-collab-bo.md)
- Datasets relacionados: [Publicaciones Científicas de Bolivia](bolivia-science-works.md), [Instituciones Académicas y Científicas de Bolivia](bolivia-institutions.md), [Disciplinas y Áreas Temáticas de la Ciencia en Bolivia](bolivia-topics.md)

[^dp-collaborations]: Contrato Frictionless Data Package (`datasets/bolivia-collaborations/datapackage.yaml`) de las 10 columnas de `data/bolivia_collaborations.csv`.
