---
type: Dataset
title: Cobertura y corroboración por fuente bibliográfica de Bolivia
description: Resumen cuantitativo de las 7 fuentes bibliográficas integradas (OpenAlex, Crossref, Europe
  PMC, SciELO Bolivia, arXiv, Semantic Scholar y ORCID) con registros totales, únicos, corroborados, OA,
  DOI y ORCID.
resource: /datasets/bolivia-source-coverage/bolivia_source_coverage.csv
tags:
- bolivia
- sources
- corroboration
- provenance
- multisource
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-bolivia-source-coverage
  resource: /datasets/bolivia-source-coverage/datapackage.yaml
  title: Data Package Frictionless de Cobertura y corroboración por fuente bibliográfica de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Cobertura por fuente bibliográfica
      en: Bolivia bibliographic source coverage
  coverage:
    temporal:
      start: '1996-01-01'
      end: '2026-12-25'
      accrual_periodicity: P1W
    spatial_bbox:
    - -69.64
    - -22.9
    - -57.45
    - -9.67
  metadata:
  - standard: datapackage/2.0
    path: /datasets/bolivia-source-coverage/datapackage.yaml
    sha256: 531d639168f254563f70a9956b6a45b89a812605bfaef99b0ed640bc48f7a38b
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /datasets/bolivia-source-coverage/datapackage.yaml
    sha256: 531d639168f254563f70a9956b6a45b89a812605bfaef99b0ed640bc48f7a38b
    format: yaml
  distributions:
  - path: /datasets/bolivia-source-coverage/bolivia_source_coverage.csv
    sha256: acc53a6ea60634c43eb7fd97defecebcab4a17ddc185d5e25a1178555259e6b8
    media_type: text/csv
    format: csv
    byte_size: 892
  - path: /datasets/bolivia-source-coverage/bolivia_source_coverage.parquet
    sha256: decc46fff1aff81c4c18ca5868233db5cc0ef96f79b84a2800eacd6b74033293
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 9083
  lineage:
  - relation: prov:wasGeneratedBy
    ref: https://github.com/andres-chirinos/ciencia/blob/main/scripts/build_processed_data.py
    engine: python
    job: build_processed_data
  - relation: prov:wasDerivedFrom
    path: /datasets/bolivia-science-works.md
  - relation: prov:wasDerivedFrom
    path: /services/openalex.md
  - relation: prov:wasDerivedFrom
    path: /services/crossref.md
  - relation: prov:wasDerivedFrom
    path: /services/europepmc.md
  - relation: prov:wasDerivedFrom
    path: /services/scielo.md
  - relation: prov:wasDerivedFrom
    path: /services/arxiv.md
  - relation: prov:wasDerivedFrom
    path: /services/semantic-scholar.md
  - relation: prov:wasDerivedFrom
    path: /services/orcid.md
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
  - predicate: dcat:theme
    path: /concepts/scientific-publication.md
  - predicate: skos:related
    path: /classifications/bibliographic-sources.md
  - predicate: skos:related
    path: /rules/corroboracion-multifuente.md
  - predicate: skos:related
    path: /variables/bibliographic-source.md
---

# Cobertura y corroboración por fuente bibliográfica de Bolivia

Consolida las **7 fuentes bibliográficas** del observatorio en un registro de grano `source_code` bajo contrato Frictionless[^dp-bolivia-source-coverage], midiendo cobertura total, exclusividad, tasa de corroboración cruzada, disponibilidad de DOI, perfiles ORCID y acceso abierto conforme a [corroboracion-multifuente](../rules/corroboracion-multifuente.md). Alimenta el cómputo [source-corroboration-bo](../computations/source-corroboration-bo.md).
