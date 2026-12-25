---
type: API Endpoint
title: Servicio API SciELO
description: Conector hacia la red científica latinoamericana y caribeña SciELO (incluyendo colección
  SciELO Bolivia).
resource: https://search.scielo.org/
tags:
- api
- bibliometrics
- scielo
- TLP:CLEAR
status: stable
generated:
  by: biblio-okf/0.1.0
  at: '2026-11-29T16:00:00Z'
sources:
- id: scielo-docs
  resource: https://scielo.readthedocs.io/
  title: SciELO Technical Documentation
x-odkn:
  labels:
    pref_label:
      es: Servicio API SciELO
      en: scielo API service
  contracts:
  - standard: openapi/3.1.0
    path: /services/scielo/openapi.yaml
    sha256: a97af8540bc5f077c888c916e7a94e8678d48423d68b869dcde267af48362203
    format: yaml
  relations:
  - predicate: skos:related
    path: /concepts/scientific-publication.md
  - predicate: skos:related
    path: /classifications/bibliographic-sources.md
  - predicate: skos:exactMatch
    ref: wd:Q1420342
---

# Servicio API SciELO

Conector hacia la red científica latinoamericana y caribeña SciELO (incluyendo colección SciELO Bolivia). La especificación de contrato OpenAPI 3.1 reside en `./scielo/openapi.yaml` y su documentación de referencia está registrada en `SciELO Technical Documentation`[^scielo-docs].

- Concepto relacionado: [Publicación Científica](../concepts/scientific-publication.md)
- Clasificación de fuentes: [Fuentes bibliográficas](../classifications/bibliographic-sources.md)
