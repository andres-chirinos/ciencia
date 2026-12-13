---
type: Dataset
title: "Instituciones Académicas y Científicas de Bolivia"
description: "Indicadores bibliométricos por institución boliviana (universidades públicas, privadas, institutos de investigación y museos), con identificador ROR, departamento, volumen de producción, tasa de acceso abierto, citaciones e índice h estimado."
resource: "/data/bolivia_institutions.csv"
tags:
  - bolivia
  - institutions
  - ror
  - universities
  - bibliometrics
  - "TLP:CLEAR"
status: stable
generated:
  by: "process:bolivia-science-harvester"
  at: "2026-11-29T17:28:29Z"
sources:
  - id: dp-institutions
    resource: "/datasets/bolivia-institutions/datapackage.yaml"
    title: "Data Package de Instituciones Académicas y Científicas de Bolivia"
x-odkn:
  labels:
    pref_label:
      es: "Instituciones Académicas y Científicas de Bolivia"
      en: "Bolivian Academic and Research Institutions"
    alt_label:
      es:
        - "Universidades y centros de investigación de Bolivia"
      en:
        - "Bolivian Research Organizations"
  coverage:
    temporal:
      start: "2010-01-01"
      end: "2026-12-31"
      accrual_periodicity: "P1W"
    spatial_bbox: [-69.64, -22.90, -57.45, -9.67]
  metadata:
    - standard: "datapackage/2.0"
      path: "/datasets/bolivia-institutions/datapackage.yaml"
      sha256: "bd28ec34f07b89b230182dba675ef3f74a5f8076767903bd4bc1c7655e5dc7e2"
      license: "CC-BY-4.0"
      publisher:
        name: "Ciencia Abierta Bolivia"
  contracts:
    - standard: "tableschema/datapackage"
      path: "/datasets/bolivia-institutions/datapackage.yaml"
      sha256: "bd28ec34f07b89b230182dba675ef3f74a5f8076767903bd4bc1c7655e5dc7e2"
      format: "yaml"
  distributions:
    - path: "/data/bolivia_institutions.csv"
      sha256: "ae68cc1f5c3e553d682255c00d0e3b53c68626128a3138b270dde963d1b72e2b"
      media_type: "text/csv"
      format: "csv"
      byte_size: 4658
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
      path: "/concepts/research-institution.md"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q3918"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q31855"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q750"
---

# Instituciones Académicas y Científicas de Bolivia

Consolida la producción científica, impacto por citación y adopción de acceso abierto de las principales universidades e institutos de investigación de Bolivia, enlazados mediante identificadores ROR (`https://ror.org/...`).[^dp-institutions]

## Contrato y Distribución

- **Contrato Frictionless:** [bolivia-institutions/datapackage.yaml](bolivia-institutions/datapackage.yaml) (`tableschema/datapackage`, 16 campos).
- **Distribución física:** `data/bolivia_institutions.csv` (25 instituciones en 7 departamentos).
- **Motor analítico:** Vista DuckDB `institutions` en `BoliviaScienceAnalytics`.

## Conceptos, Cómputos y Datasets Relacionados

- Conceptos semánticos: [Bolivia](../concepts/bolivia.md), [Institución de Investigación](../concepts/research-institution.md)
- Cómputo atestado: [Ranking de Instituciones de Investigación de Bolivia](../computations/institution-ranking-bo.md)
- Datasets relacionados: [Publicaciones Científicas de Bolivia](bolivia-science-works.md), [Serie Anual de Producción Científica](bolivia-annual.md), [Colaboraciones Científicas Internacionales de Bolivia](bolivia-collaborations.md), [Disciplinas y Áreas Temáticas de la Ciencia en Bolivia](bolivia-topics.md)

[^dp-institutions]: Contrato Frictionless Data Package (`datasets/bolivia-institutions/datapackage.yaml`) de las 16 columnas de `data/bolivia_institutions.csv`.
