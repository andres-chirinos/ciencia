---
type: API Endpoint
title: Servicio API Semantic Scholar
description: Conector hacia el grafo académico de Semantic Scholar con resúmenes, citas e influencia.
resource: https://api.semanticscholar.org/graph/v1/paper/search
tags:
- api
- bibliometrics
- semantic-scholar
- TLP:CLEAR
status: stable
generated:
  by: biblio-okf/0.1.0
  at: '2026-11-29T16:00:00Z'
sources:
- id: semantic-scholar-docs
  resource: https://api.semanticscholar.org/api-docs/
  title: Semantic Scholar Academic Graph API
x-odkn:
  labels:
    pref_label:
      es: Servicio API Semantic Scholar
      en: semantic-scholar API service
  contracts:
  - standard: openapi/3.1.0
    path: /services/semantic-scholar/openapi.yaml
    sha256: cc4b5337bda714335253bfcc9a1d2400a558f9e326c80472635bc67ee0eb7612
    format: yaml
  relations:
  - predicate: skos:related
    path: /concepts/scientific-publication.md
  - predicate: skos:related
    path: /classifications/bibliographic-sources.md
  - predicate: skos:exactMatch
    ref: wd:Q22908627
---

# Servicio API Semantic Scholar

Conector hacia el grafo académico de Semantic Scholar con resúmenes, citas e influencia. La especificación de contrato OpenAPI 3.1 reside en `./semantic-scholar/openapi.yaml` y su documentación de referencia está registrada en `Semantic Scholar Academic Graph API`[^semantic-scholar-docs].

- Concepto relacionado: [Publicación Científica](../concepts/scientific-publication.md)
- Clasificación de fuentes: [Fuentes bibliográficas](../classifications/bibliographic-sources.md)
