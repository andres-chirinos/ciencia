---
type: Dataset
title: "Disciplinas y Áreas Temáticas de la Ciencia en Bolivia"
description: "Distribución temática de la producción científica boliviana (Medicina y Salud Pública, Ciencias Agrícolas y Biológicas, Ciencias de la Tierra y Ambiente/Litio, Ingeniería y Computación, Ciencias Sociales y Economía, Física y Astronomía, Química y áreas afines), incluyendo participación porcentual, acceso abierto y crecimiento 2015–2025."
resource: "/data/bolivia_topics.csv"
tags:
  - bolivia
  - disciplines
  - topics
  - openalex
  - open-science
  - "TLP:CLEAR"
status: stable
generated:
  by: "process:bolivia-science-harvester"
  at: "2026-11-29T17:28:29Z"
sources:
  - id: dp-topics
    resource: "/datasets/bolivia-topics/datapackage.yaml"
    title: "Data Package de Disciplinas y Áreas Temáticas de la Ciencia en Bolivia"
x-odkn:
  labels:
    pref_label:
      es: "Disciplinas y Áreas Temáticas de la Ciencia en Bolivia"
      en: "Scientific Disciplines and Research Topics in Bolivia"
    alt_label:
      es:
        - "Áreas temáticas científicas de Bolivia"
      en:
        - "Bolivian Research Fields"
  coverage:
    temporal:
      start: "2010-01-01"
      end: "2026-12-31"
      accrual_periodicity: "P1W"
    spatial_bbox: [-69.64, -22.90, -57.45, -9.67]
  metadata:
    - standard: "datapackage/2.0"
      path: "/datasets/bolivia-topics/datapackage.yaml"
      sha256: "ee5cc6b0e0baff4c3c31e8e04d12d5170f7048c33f417bb6e73ea7b1fd39d8c0"
      license: "CC-BY-4.0"
      publisher:
        name: "Ciencia Abierta Bolivia"
  contracts:
    - standard: "tableschema/datapackage"
      path: "/datasets/bolivia-topics/datapackage.yaml"
      sha256: "ee5cc6b0e0baff4c3c31e8e04d12d5170f7048c33f417bb6e73ea7b1fd39d8c0"
      format: "yaml"
  distributions:
    - path: "/data/bolivia_topics.csv"
      sha256: "c4a06715ef59d4899342774c47708a801c155c7c49f42b4c1dbe5755fd6f0fd3"
      media_type: "text/csv"
      format: "csv"
      byte_size: 1415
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
      ref: "wd:Q11862829"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q336"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q750"
---

# Disciplinas y Áreas Temáticas de la Ciencia en Bolivia

Agrega la producción científica boliviana por disciplina y campo temático OpenAlex, destacando áreas estratégicas como Salud Pública y Biología de Altura, Ciencias Agrícolas y Biodiversidad, Evaporítica/Litio, Física de Rayos Cósmicos en Chacaltaya e Ingeniería y Computación.[^dp-topics]

## Contrato y Distribución

- **Contrato Frictionless:** [bolivia-topics/datapackage.yaml](bolivia-topics/datapackage.yaml) (`tableschema/datapackage`, 10 campos).
- **Distribución física:** `data/bolivia_topics.csv` (15 disciplinas agregadas).
- **Motor analítico:** Vista DuckDB `topics` en `BoliviaScienceAnalytics`.

## Conceptos, Cómputos y Datasets Relacionados

- Conceptos semánticos: [Bolivia](../concepts/bolivia.md), [Publicación Científica](../concepts/scientific-publication.md), [Acceso Abierto](../concepts/open-access.md)
- Cómputo atestado: [Producción Científica Anual de Bolivia](../computations/annual-production-bo.md)
- Datasets relacionados: [Publicaciones Científicas de Bolivia](bolivia-science-works.md), [Serie Anual de Producción Científica](bolivia-annual.md), [Colaboraciones Científicas Internacionales de Bolivia](bolivia-collaborations.md)

[^dp-topics]: Contrato Frictionless Data Package (`datasets/bolivia-topics/datapackage.yaml`) de las 10 columnas de `data/bolivia_topics.csv`.
