---
type: Variable
title: Fuente bibliográfica
description: Código canónico de la base o registro bibliográfico (`openalex`, `crossref`, `europepmc`,
  `scielo`, `arxiv`, `semantic_scholar`, `orcid`).
resource: /datasets/bolivia-source-coverage/datapackage.yaml#bolivia_source_coverage_csv/source_code
tags:
- variable
- sources
- provenance
- federated
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-src-code
  resource: /datasets/bolivia-source-coverage/datapackage.yaml
  title: Contrato Frictionless de cobertura por fuente bibliográfica
x-odkn:
  labels:
    pref_label:
      es: Fuente bibliográfica
      en: Bibliographic source code
  relations:
  - predicate: dct:conformsTo
    path: /classifications/bibliographic-sources.md
  - predicate: skos:exactMatch
    path: /classifications/bibliographic-sources.md
  - predicate: skos:related
    path: /rules/corroboracion-multifuente.md
---

# Fuente bibliográfica

Variable categórica exacta vinculada al campo `source_code` de [bolivia-source-coverage](../datasets/bolivia-source-coverage.md)[^dp-src-code] y gobernada por la [clasificación `bibliographic-sources`](../classifications/bibliographic-sources.md), cuyos códigos remiten a los servicios OpenAPI en `../services/`.
