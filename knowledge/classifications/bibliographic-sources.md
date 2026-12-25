---
type: Classification
title: Clasificación de fuentes bibliográficas federadas
description: Vocabulario controlado de las 7 fuentes bibliográficas y registros integrados (OpenAlex,
  Crossref, Europe PMC, SciELO Bolivia, arXiv, Semantic Scholar y ORCID) vinculados a sus servicios OpenAPI.
resource: /classifications/bibliographic-sources/bibliographic_sources.csv
tags:
- classification
- sources
- bibliometrics
- federated
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-bibliographic-sources
  resource: /classifications/bibliographic-sources/datapackage.yaml
  title: Contrato Frictionless de Clasificación de fuentes bibliográficas federadas
x-odkn:
  labels:
    pref_label:
      es: Fuentes bibliográficas
      en: Federated bibliographic sources
  metadata:
  - standard: datapackage/2.0
    path: /classifications/bibliographic-sources/datapackage.yaml
    sha256: a93fcd2fa9e8a6e2e343ea42c6a893495a105e17c483333181b2affaac8a1a7c
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /classifications/bibliographic-sources/datapackage.yaml
    sha256: a93fcd2fa9e8a6e2e343ea42c6a893495a105e17c483333181b2affaac8a1a7c
    format: yaml
  distributions:
  - path: /classifications/bibliographic-sources/bibliographic_sources.csv
    sha256: c04b09dad36f6a27e2f83ce69a80d1a65d83f252fd7718d5e01894438429a822
    media_type: text/csv
    format: csv
    byte_size: 797
  - path: /classifications/bibliographic-sources/bibliographic_sources.parquet
    sha256: 08d73f0fc2cd46944f4a7a7cf9588ed2d2eb9d3597f29d11d6164d9923d73bb4
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 5633
  relations:
  - predicate: skos:related
    path: /services/openalex.md
  - predicate: skos:related
    path: /services/crossref.md
  - predicate: skos:related
    path: /services/europepmc.md
  - predicate: skos:related
    path: /services/scielo.md
  - predicate: skos:related
    path: /services/arxiv.md
  - predicate: skos:related
    path: /services/semantic-scholar.md
  - predicate: skos:related
    path: /services/orcid.md
  - predicate: skos:related
    path: /datasets/bolivia-source-coverage.md
  - predicate: skos:related
    path: /variables/bibliographic-source.md
  - predicate: skos:related
    path: /rules/corroboracion-multifuente.md
---

# Clasificación de fuentes bibliográficas federadas

Vocabulario controlado de las **7 fuentes bibliográficas** del observatorio descrito en su contrato Frictionless[^dp-bibliographic-sources], enlazado directamente con cada contrato OpenAPI en `../services/` (`openalex`, `crossref`, `europepmc`, `scielo`, `arxiv`, `semantic-scholar`, `orcid`) y gobernado por la [regla de corroboración multifuente](../rules/corroboracion-multifuente.md).
