---
type: dcat:Dataset
nature: tabular
title: Colaboraciones Científicas Internacionales de Bolivia
description: Estadísticas de coautoría científica internacional entre instituciones de Bolivia y países socios (EE.UU., Brasil, España, Argentina, Francia, Alemania, Perú, Reino Unido, Chile, México, Suiza, Bélgica, Colombia, Suecia y otros), con impacto por citación y distribución regional.
license: CC-BY-4.0
tags:
  - bolivia
  - international-collaboration
  - coauthorship
  - openalex
  - science-diplomacy
dimensions:
  - country_code
  - region
  - top_shared_discipline
skos:
  - https://www.wikidata.org/wiki/Q336
  - https://www.wikidata.org/wiki/Q750
  - https://www.wikidata.org/wiki/Q6256
generated:
  by: process:bolivia-science-harvester
  at: "2026-11-29T17:28:29Z"
status: stable
contracts:
  - type: datapackage
    path: bolivia-collaborations/datapackage.yaml
semantic_fields:
  - field_name: shared_works_count
    rdf_type: https://schema.org/Number
    unit: http://qudt.org/vocab/unit/NUM
    aggregation_behavior: sum
  - field_name: oa_shared_works_count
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
  - field_name: share_of_intl_pct
    rdf_type: https://schema.org/QuantitativeValue
    unit: http://qudt.org/vocab/unit/PERCENT
    aggregation_behavior: sum
lineage:
  transformations:
    - step: harvest_bolivia
      tool: scripts/harvest_bolivia.py
      hash: sha256:0fc9aa02e49a9996965c3639c4960247daa427ab4f77128ea1203178aa365650
  version: 1.0.0
  updated_at: "2026-11-29T17:28:29Z"
---

# Colaboraciones Científicas Internacionales de Bolivia

Cuantifica las redes internacionales de coautoría de la ciencia boliviana por país socio y macro-región, permitiendo comparar tasas de acceso abierto y promedio de citas entre colaboraciones de América Latina, Europa, América del Norte y Asia-Pacífico.

## Contrato y Distribuciones

- **Contrato Frictionless:** [bolivia-collaborations/datapackage.yaml](bolivia-collaborations/datapackage.yaml)
- **Distribuciones físicas:** `data/bolivia_collaborations.parquet` y `data/bolivia_collaborations.csv`
- **Motor analítico:** Vista DuckDB `collaborations` en `BoliviaScienceAnalytics`.

## Conceptos, Cómputos y Datasets Relacionados

- Conceptos semánticos: [Bolivia](/concepts/bolivia.md), [Publicación Científica](/concepts/scientific-publication.md)
- Cómputo atestado: [Colaboración Científica Internacional de Bolivia](/computations/international-collab-bo.md)
- Dataset relacionado: [Disciplinas y Áreas Temáticas en Bolivia](bolivia-topics.md)
