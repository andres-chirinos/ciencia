---
type: dcat:Dataset
nature: tabular
title: Instituciones Académicas y Científicas de Bolivia
description: Indicadores bibliométricos por institución boliviana (universidades públicas, privadas, institutos de investigación y museos), con identificador ROR, departamento, volumen de producción, tasa de acceso abierto, citaciones e índice h estimado.
license: CC-BY-4.0
tags:
  - bolivia
  - institutions
  - ror
  - universities
  - bibliometrics
dimensions:
  - department
  - city
  - institution_type
  - top_discipline
skos:
  - https://www.wikidata.org/wiki/Q3918
  - https://www.wikidata.org/wiki/Q31855
  - https://www.wikidata.org/wiki/Q750
generated:
  by: process:bolivia-science-harvester
  at: "2026-11-29T17:28:29Z"
status: stable
contracts:
  - type: datapackage
    path: bolivia-institutions/datapackage.yaml
semantic_fields:
  - field_name: institution_id
    rdf_type: https://schema.org/identifier
    unit: http://qudt.org/vocab/unit/NUM
    aggregation_behavior: count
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
  - field_name: avg_citations
    rdf_type: https://schema.org/QuantitativeValue
    unit: http://qudt.org/vocab/unit/NUM
    aggregation_behavior: avg
lineage:
  transformations:
    - step: harvest_bolivia
      tool: scripts/harvest_bolivia.py
      hash: sha256:d2da4d3114461e3222cb6d9cbe41389a7e60801ddb92d2523fdd15ffa5c188ae
  version: 1.0.0
  updated_at: "2026-11-29T17:28:29Z"
---

# Instituciones Académicas y Científicas de Bolivia

Consolida la producción científica, impacto por citación y adopción de acceso abierto de las principales universidades e institutos de investigación en los nueve departamentos de Bolivia, enlazados mediante identificadores ROR (`https://ror.org/...`).

## Contrato y Distribuciones

- **Contrato Frictionless:** [bolivia-institutions/datapackage.yaml](bolivia-institutions/datapackage.yaml)
- **Distribuciones físicas:** `data/bolivia_institutions.parquet` y `data/bolivia_institutions.csv`
- **Motor analítico:** Vista DuckDB `institutions` en `BoliviaScienceAnalytics`.

## Conceptos, Cómputos y Datasets Relacionados

- Conceptos semánticos: [Bolivia](/concepts/bolivia.md), [Institución de Investigación](/concepts/research-institution.md)
- Cómputo atestado: [Ranking de Instituciones Científicas de Bolivia](/computations/institution-ranking-bo.md)
- Datasets relacionados: [Colaboraciones Internacionales de Bolivia](bolivia-collaborations.md), [Disciplinas y Áreas Temáticas en Bolivia](bolivia-topics.md)
