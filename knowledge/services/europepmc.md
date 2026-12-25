---
type: API Endpoint
title: Servicio API Europe PMC
description: Conector hacia la base abierta de literatura biomédica y ciencias de la vida Europe PMC.
resource: https://www.ebi.ac.uk/europepmc/webservices/rest/search
tags:
- api
- bibliometrics
- europepmc
- TLP:CLEAR
status: stable
generated:
  by: biblio-okf/0.1.0
  at: '2026-11-29T16:00:00Z'
sources:
- id: europepmc-docs
  resource: https://europepmc.org/RestfulWebService
  title: Europe PMC RESTful Web Service
x-odkn:
  labels:
    pref_label:
      es: Servicio API Europe PMC
      en: europepmc API service
  contracts:
  - standard: openapi/3.1.0
    path: /services/europepmc/openapi.yaml
    sha256: af971ba10d93457b6ab0b19cf0ed2179f68b4ee1dc8fcc8f2432cf3f99300fd9
    format: yaml
  relations:
  - predicate: skos:related
    path: /concepts/scientific-publication.md
  - predicate: skos:related
    path: /classifications/bibliographic-sources.md
  - predicate: skos:exactMatch
    ref: wd:Q5412157
---

# Servicio API Europe PMC

Conector hacia la base abierta de literatura biomédica y ciencias de la vida Europe PMC. La especificación de contrato OpenAPI 3.1 reside en `./europepmc/openapi.yaml` y su documentación de referencia está registrada en `Europe PMC RESTful Web Service`[^europepmc-docs].

- Concepto relacionado: [Publicación Científica](../concepts/scientific-publication.md)
- Clasificación de fuentes: [Fuentes bibliográficas](../classifications/bibliographic-sources.md)
