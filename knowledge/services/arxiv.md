---
type: API Endpoint
title: Servicio API arXiv
description: Conector hacia el repositorio abierto de preimpresiones arXiv en física, matemáticas, computación
  y áreas afines.
resource: https://export.arxiv.org/api/query
tags:
- api
- bibliometrics
- arxiv
- TLP:CLEAR
status: stable
generated:
  by: biblio-okf/0.1.0
  at: '2026-11-29T16:00:00Z'
sources:
- id: arxiv-docs
  resource: https://info.arxiv.org/help/api/index.html
  title: arXiv API User Manual
x-odkn:
  labels:
    pref_label:
      es: Servicio API arXiv
      en: arxiv API service
  contracts:
  - standard: openapi/3.1.0
    path: /services/arxiv/openapi.yaml
    sha256: eb90373d5a5a5a1610b3ee9565b4e25ae02ee52a0940257be34246b561c9a382
    format: yaml
  relations:
  - predicate: skos:related
    path: /concepts/scientific-publication.md
  - predicate: skos:related
    path: /classifications/bibliographic-sources.md
  - predicate: skos:exactMatch
    ref: wd:Q118398
---

# Servicio API arXiv

Conector hacia el repositorio abierto de preimpresiones arXiv en física, matemáticas, computación y áreas afines. La especificación de contrato OpenAPI 3.1 reside en `./arxiv/openapi.yaml` y su documentación de referencia está registrada en `arXiv API User Manual`[^arxiv-docs].

- Concepto relacionado: [Publicación Científica](../concepts/scientific-publication.md)
- Clasificación de fuentes: [Fuentes bibliográficas](../classifications/bibliographic-sources.md)
