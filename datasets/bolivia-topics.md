---
type: dcat:Dataset
nature: tabular
title: Disciplinas y Áreas Temáticas de la Ciencia en Bolivia
description: Distribución temática de la producción científica boliviana (Medicina y Salud Pública, Ciencias Agrícolas y Biológicas, Ciencias de la Tierra y Ambiente/Litio, Ingeniería y Computación, Ciencias Sociales y Economía, Física y Astronomía, Química y áreas afines), incluyendo participación porcentual, acceso abierto y crecimiento 2015–2025.
license: CC-BY-4.0
tags:
  - bolivia
  - disciplines
  - topics
  - openalex
  - open-science
dimensions:
  - topic_id
  - topic_name
  - field_name
skos:
  - https://www.wikidata.org/wiki/Q11862829
  - https://www.wikidata.org/wiki/Q336
  - https://www.wikidata.org/wiki/Q750
generated:
  by: process:bolivia-science-harvester
  at: "2026-11-29T17:28:29Z"
status: stable
contracts:
  - type: datapackage
    path: bolivia-topics/datapackage.yaml
semantic_fields:
  - field_name: works_count
    rdf_type: https://schema.org/Number
    unit: http://qudt.org/vocab/unit/NUM
    aggregation_behavior: sum
  - field_name: oa_works_count
    rdf_type: https://schema.org/Number
    unit: http://qudt.org/vocab/unit/NUM
    aggregation_behavior: sum
  - field_name: oa_rate
    rdf_type: https://schema.org/QuantitativeValue
    unit: http://qudt.org/vocab/unit/PERCENT
    aggregation_behavior: avg
  - field_name: cited_by_count
    rdf_type: https://schema.org/citation
    unit: http://qudt.org/vocab/unit/NUM
    aggregation_behavior: sum
  - field_name: share_pct
    rdf_type: https://schema.org/QuantitativeValue
    unit: http://qudt.org/vocab/unit/PERCENT
    aggregation_behavior: sum
  - field_name: growth_2015_2025_pct
    rdf_type: https://schema.org/QuantitativeValue
    unit: http://qudt.org/vocab/unit/PERCENT
    aggregation_behavior: avg
lineage:
  transformations:
    - step: harvest_bolivia
      tool: scripts/harvest_bolivia.py
      hash: sha256:d2da4d3114461e3222cb6d9cbe41389a7e60801ddb92d2523fdd15ffa5c188ae
  version: 1.0.0
  updated_at: "2026-11-29T17:28:29Z"
---

# Disciplinas y Áreas Temáticas de la Ciencia en Bolivia

Agrega la producción científica boliviana por disciplina y campo temático OpenAlex, destacando áreas estratégicas como Salud Pública y Biología de Altura, Ciencias Agrícolas y Biodiversidad, Evapórítica/Litio, Física de Rayos Cósmicos en Chacaltaya e Ingeniería y Computación.

## Contrato y Distribuciones

- **Contrato Frictionless:** [bolivia-topics/datapackage.yaml](bolivia-topics/datapackage.yaml)
- **Distribuciones físicas:** `data/bolivia_topics.parquet` y `data/bolivia_topics.csv`
- **Motor analítico:** Vista DuckDB `topics` en `BoliviaScienceAnalytics`.

## Conceptos y Cómputos Relacionados

- Conceptos semánticos: [Bolivia](/concepts/bolivia.md), [Publicación Científica](/concepts/scientific-publication.md), [Acceso Abierto](/concepts/open-access.md)
- Cómputo atestado: [Producción Científica Anual de Bolivia](/computations/annual-production-bo.md)
