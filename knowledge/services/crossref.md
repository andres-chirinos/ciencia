---
type: API Endpoint
title: Servicio API Crossref
description: Conector hacia el registro oficial de metadatos DOI y citas de Crossref.
resource: https://api.crossref.org/works
tags:
- api
- bibliometrics
- crossref
- TLP:CLEAR
status: stable
generated:
  by: biblio-okf/0.1.0
  at: '2026-11-29T16:00:00Z'
sources:
- id: crossref-docs
  resource: https://api.crossref.org/swagger-ui/index.html
  title: Crossref REST API Documentation
x-odkn:
  labels:
    pref_label:
      es: Servicio API Crossref
      en: crossref API service
  contracts:
  - standard: openapi/3.1.0
    path: /services/crossref/openapi.yaml
    sha256: 7b680fcd3e654e1fec2cc5e3fd3c910226b1c72abe70be8c78387aacac3aca5b
    format: yaml
  relations:
  - predicate: skos:related
    path: /concepts/scientific-publication.md
  - predicate: skos:related
    path: /classifications/bibliographic-sources.md
  - predicate: skos:exactMatch
    ref: wd:Q5188229
---

# Servicio API Crossref

Conector hacia el registro oficial de metadatos DOI y citas de Crossref. La especificación de contrato OpenAPI 3.1 reside en `./crossref/openapi.yaml` y su documentación de referencia está registrada en `Crossref REST API Documentation`[^crossref-docs].

- Concepto relacionado: [Publicación Científica](../concepts/scientific-publication.md)
- Clasificación de fuentes: [Fuentes bibliográficas](../classifications/bibliographic-sources.md)
