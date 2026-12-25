---
type: API Endpoint
title: Servicio de Búsqueda Federada
description: Orquestador local que consulta en paralelo las 7 fuentes bibliográficas, normaliza esquemas
  y aplica deduplicación por DOI.
resource: /services/federated-search/openapi.yaml
tags:
- api
- bibliometrics
- federated-search
- TLP:CLEAR
status: stable
generated:
  by: biblio-okf/0.1.0
  at: '2026-11-29T16:00:00Z'
sources:
- id: federated-search-docs
  resource: /rules/deduplicacion-federada.md
  title: Regla de deduplicación federada
x-odkn:
  labels:
    pref_label:
      es: Servicio de Búsqueda Federada
      en: federated-search API service
  contracts:
  - standard: openapi/3.1.0
    path: /services/federated-search/openapi.yaml
    sha256: ff4a9702db006fed8e47bc6c1e788aa086f457c7e42be3c99a0e545c14810b6e
    format: yaml
  relations:
  - predicate: skos:related
    path: /concepts/scientific-publication.md
  - predicate: skos:related
    path: /classifications/bibliographic-sources.md
  - predicate: skos:exactMatch
    ref: wd:Q591041
---

# Servicio de Búsqueda Federada

Orquestador local que consulta en paralelo las 7 fuentes bibliográficas, normaliza esquemas y aplica deduplicación por DOI. La especificación de contrato OpenAPI 3.1 reside en `./federated-search/openapi.yaml` y su documentación de referencia está registrada en `Regla de deduplicación federada`[^federated-search-docs].

- Concepto relacionado: [Publicación Científica](../concepts/scientific-publication.md)
- Clasificación de fuentes: [Fuentes bibliográficas](../classifications/bibliographic-sources.md)
