---
type: dcat:DataService
id: biblio-arxiv-service
nature: api
title: Conector arXiv (Preprints Atom XML)
description: Conector ejecutable con parser XML protegido contra XXE para buscar preprints científicos en arXiv.org (PDF, categorías y DOIs asociados).
license: CC-BY-4.0
conformsTo: https://openknowledge.org/okf/v0.4
tags: [arxiv, preprints, open-access, connector]
status: stable
skos:
  - https://www.wikidata.org/wiki/Q118398
  - https://www.wikidata.org/wiki/Q591041
sources:
  - https://export.arxiv.org/api/query
generated:
  by: agent:biblio-okf/0.1
  at: "2026-11-29T16:00:00Z"
contracts:
  - type: okf-cli
    binary: python3
    subcommand: scripts/run_arxiv.py
    action: odrl:read
    inputs:
      - name: query
        flag: --query
        type: string
        required: true
        description: Consulta de preprints en arXiv.
      - name: limit
        flag: --limit
        type: integer
        required: false
        description: Límite de preprints a devolver.
      - name: country
        flag: --country
        type: string
        required: false
        description: Código de país opcional para filtrado local.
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
        description: Filtrar solo registros con acceso abierto.
      - name: offline
        flag: --offline
        type: boolean
        required: false
        description: Modo offline determinista usando caché y respaldo local.
      - name: format
        flag: --format
        type: string
        required: false
        description: Formato de salida (json, okf, bibtex).
    outputs:
      format: json
      concept: okf:SearchResponse
      description: Respuesta normalizada SearchResponse con preprints de arXiv.
  - type: openapi
    path: arxiv/openapi.yaml
---

# Conector arXiv

Consulta el feed Atom XML de [arXiv](https://export.arxiv.org/api/query) con protección XXE (`parse_xml_safe`), mapeando preprints hacia [Publicación Científica](../concepts/scientific-publication.md).

## Uso CLI (`okf exec`)

```bash
okf exec connectors/arxiv.md -param query="cosmic rays chacaltaya" -param limit=5 -param offline=true
```
