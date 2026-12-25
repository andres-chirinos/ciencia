---
type: API Endpoint
title: Servicio API ORCID
description: Conector hacia el registro público de investigadores e identificadores persistentes ORCID.
resource: https://pub.orcid.org/v3.0/expanded-search/
tags:
- api
- bibliometrics
- orcid
- TLP:CLEAR
status: stable
generated:
  by: biblio-okf/0.1.0
  at: '2026-11-29T16:00:00Z'
sources:
- id: orcid-docs
  resource: https://info.orcid.org/documentation/api-tutorials/
  title: ORCID Public API Documentation
x-odkn:
  labels:
    pref_label:
      es: Servicio API ORCID
      en: orcid API service
  contracts:
  - standard: openapi/3.1.0
    path: /services/orcid/openapi.yaml
    sha256: 4734fd7ba0d098f49d2d3e9de8a0f83a1265518706d441a702a1ef7eba6c4f74
    format: yaml
  relations:
  - predicate: skos:related
    path: /concepts/scientific-publication.md
  - predicate: skos:related
    path: /classifications/bibliographic-sources.md
  - predicate: skos:exactMatch
    ref: wd:Q51044
---

# Servicio API ORCID

Conector hacia el registro público de investigadores e identificadores persistentes ORCID. La especificación de contrato OpenAPI 3.1 reside en `./orcid/openapi.yaml` y su documentación de referencia está registrada en `ORCID Public API Documentation`[^orcid-docs].

- Concepto relacionado: [Publicación Científica](../concepts/scientific-publication.md)
- Clasificación de fuentes: [Fuentes bibliográficas](../classifications/bibliographic-sources.md)
