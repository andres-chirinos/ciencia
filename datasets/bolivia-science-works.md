---
type: dcat:Dataset
nature: tabular
title: Publicaciones Científicas de Bolivia (2010–2026)
description: Corpus bibliográfico tabular de publicaciones científicas con afiliación en instituciones de Bolivia (OpenAlex, SciELO, arXiv, Crossref y Europe PMC), incluyendo metadatos de acceso abierto, citaciones, disciplinas y coautoría internacional.
license: CC-BY-4.0
tags:
  - bolivia
  - openalex
  - scielo
  - arxiv
  - open-access
  - bibliometrics
dimensions:
  - year
  - department
  - primary_institution
  - primary_topic
  - source
  - is_open_access
skos:
  - https://www.wikidata.org/wiki/Q591041
  - https://www.wikidata.org/wiki/Q13442814
  - https://www.wikidata.org/wiki/Q750
  - https://www.wikidata.org/wiki/Q232932
generated:
  by: process:bolivia-science-harvester
  at: "2026-11-29T17:28:29Z"
status: stable
contracts:
  - type: datapackage
    path: bolivia-science-works/datapackage.yaml
semantic_fields:
  - field_name: id
    rdf_type: https://schema.org/identifier
    unit: http://qudt.org/vocab/unit/NUM
    aggregation_behavior: count
  - field_name: year
    rdf_type: https://schema.org/datePublished
    unit: http://qudt.org/vocab/unit/YR
    aggregation_behavior: none
  - field_name: cited_by_count
    rdf_type: https://schema.org/citation
    unit: http://qudt.org/vocab/unit/NUM
    aggregation_behavior: sum
  - field_name: is_open_access
    rdf_type: https://schema.org/isAccessibleForFree
    unit: http://qudt.org/vocab/unit/NUM
    aggregation_behavior: count
  - field_name: primary_institution
    rdf_type: https://schema.org/Organization
    unit: http://qudt.org/vocab/unit/NUM
    aggregation_behavior: none
lineage:
  transformations:
    - step: harvest_bolivia
      tool: scripts/harvest_bolivia.py
      hash: sha256:0fc9aa02e49a9996965c3639c4960247daa427ab4f77128ea1203178aa365650
  version: 1.0.0
  updated_at: "2026-11-29T17:28:29Z"
---

# Publicaciones Científicas de Bolivia (2010–2026)

Este dataset reúne publicaciones científicas indexadas con al menos una afiliación institucional en Bolivia (`country_code: BO`). Incluye identificadores persistentes (`openalex_id`, `doi`, `arxiv_id`, `pmid`), resúmenes, autores, instituciones bolivianas y socias, departamento, tema principal, estado de acceso abierto y conteo de citas.

## Contrato y Distribuciones

- **Contrato Frictionless:** [bolivia-science-works/datapackage.yaml](bolivia-science-works/datapackage.yaml)
- **Distribuciones físicas:** `data/bolivia_works.parquet` y `data/bolivia_works.csv`
- **Motor analítico:** `BoliviaScienceAnalytics` (`src/biblio_okf/bolivia_analytics.py`) vía vista en memoria `works`.

## Conceptos, Cómputos y Datasets Relacionados

- Conceptos semánticos: [Bolivia](/concepts/bolivia.md), [Publicación Científica](/concepts/scientific-publication.md), [Acceso Abierto](/concepts/open-access.md)
- Cómputo atestado: [Producción Científica Anual de Bolivia](/computations/annual-production-bo.md)
- Datasets hermanos: [Instituciones Científicas de Bolivia](bolivia-institutions.md), [Colaboraciones Internacionales de Bolivia](bolivia-collaborations.md), [Disciplinas y Áreas Temáticas en Bolivia](bolivia-topics.md)
