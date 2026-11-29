---
type: dcat:DataService
id: biblio-europepmc-service
nature: api
title: Conector Europe PMC (Biomedicina y Ciencias de la Vida)
description: Conector ejecutable para consultar literatura biomédica en Europe PMC (PMID, PMCID, DOI, revistas y estado de acceso abierto).
license: CC-BY-4.0
conformsTo: https://openknowledge.org/okf/v0.4
tags: [europepmc, biomedicine, pubmed, connector]
status: stable
skos:
  - https://www.wikidata.org/wiki/Q5412157
  - https://www.wikidata.org/wiki/Q591041
sources:
  - https://www.ebi.ac.uk/europepmc/webservices/rest/search
generated:
  by: agent:biblio-okf/0.1
  at: "2026-11-29T16:00:00Z"
contracts:
  - type: okf-cli
    binary: python3
    subcommand: scripts/run_europepmc.py
    action: odrl:read
    inputs:
      - name: query
        flag: --query
        type: string
        required: true
        description: Consulta biomédica en Europe PMC.
      - name: limit
        flag: --limit
        type: integer
        required: false
        description: Límite de resultados.
      - name: country
        flag: --country
        type: string
        required: false
        description: Código de país opcional.
      - name: year_from
        flag: --year-from
        type: integer
        required: false
        description: Año mínimo de publicación.
      - name: year_to
        flag: --year-to
        type: integer
        required: false
        description: Año máximo de publicación.
      - name: open_access
        flag: --open-access
        type: boolean
        required: false
        description: Filtrar solo literatura en acceso abierto.
      - name: offline
        flag: --offline
        type: boolean
        required: false
        description: Ejecutar en modo offline con respaldo local.
      - name: format
        flag: --format
        type: string
        required: false
        description: Formato de salida (json, okf, bibtex).
    outputs:
      format: json
      concept: okf:SearchResponse
      description: Respuesta normalizada SearchResponse desde Europe PMC.
  - type: openapi
    path: europepmc/openapi.yaml
---

# Conector Europe PMC

Consulta la API REST de [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/search) para literatura biomédica, dengue, Chagas, altura y salud pública hacia [Publicación Científica](../concepts/scientific-publication.md).

## Uso CLI (`okf exec`)

```bash
okf exec connectors/europepmc.md -param query="chagas bolivia" -param limit=5 -param offline=true
```
