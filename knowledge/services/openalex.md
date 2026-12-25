---
type: API Endpoint
title: Servicio API OpenAlex
description: Conector OpenAPI 3.1 hacia el grafo abierto de literatura científica OpenAlex.
resource: https://api.openalex.org/works
tags:
- api
- bibliometrics
- openalex
- TLP:CLEAR
status: stable
generated:
  by: biblio-okf/0.1.0
  at: '2026-11-29T16:00:00Z'
sources:
- id: openalex-docs
  resource: https://docs.openalex.org/
  title: OpenAlex API Documentation
x-odkn:
  labels:
    pref_label:
      es: Servicio API OpenAlex
      en: openalex API service
  contracts:
  - standard: openapi/3.1.0
    path: /services/openalex/openapi.yaml
    sha256: 7508ef356d5f7e34cd2884caa2293ee1eee157eb4687e5866e111997dedae901
    format: yaml
  relations:
  - predicate: skos:related
    path: /concepts/scientific-publication.md
  - predicate: skos:related
    path: /classifications/bibliographic-sources.md
  - predicate: skos:exactMatch
    ref: wd:Q107507571
---

# Servicio API OpenAlex

Conector OpenAPI 3.1 hacia el grafo abierto de literatura científica OpenAlex. La especificación de contrato OpenAPI 3.1 reside en `./openalex/openapi.yaml` y su documentación de referencia está registrada en `OpenAlex API Documentation`[^openalex-docs].

- Concepto relacionado: [Publicación Científica](../concepts/scientific-publication.md)
- Clasificación de fuentes: [Fuentes bibliográficas](../classifications/bibliographic-sources.md)
