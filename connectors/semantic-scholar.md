---
type: dcat:DataService
id: biblio-semantic-scholar-service
nature: api
title: Conector Semantic Scholar (Grafo Académico y TLDR)
description: Conector ejecutable para el grafo académico Semantic Scholar (búsqueda de artículos, resúmenes TLDR, PDFs de acceso abierto y citas).
license: CC-BY-4.0
conformsTo: https://openknowledge.org/okf/v0.4
tags: [semantic-scholar, citations, tldr, connector]
status: stable
skos:
  - https://www.wikidata.org/wiki/Q22908627
  - https://www.wikidata.org/wiki/Q591041
sources:
  - https://api.semanticscholar.org/graph/v1/paper/search
generated:
  by: agent:biblio-okf/0.1
  at: "2026-11-29T16:00:00Z"
contracts:
  - type: okf-cli
    binary: python3
    subcommand: scripts/run_semantic_scholar.py
    action: odrl:read
    inputs:
      - name: query
        flag: --query
        type: string
        required: true
        description: Términos de búsqueda en Semantic Scholar.
      - name: limit
        flag: --limit
        type: integer
        required: false
        description: Límite de artículos a recuperar.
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
        description: Filtrar artículos con PDF de acceso abierto.
      - name: offline
        flag: --offline
        type: boolean
        required: false
        description: Usar caché local y respaldo offline.
      - name: format
        flag: --format
        type: string
        required: false
        description: Formato de salida (json, okf, bibtex).
    outputs:
      format: json
      concept: okf:SearchResponse
      description: Respuesta normalizada SearchResponse desde Semantic Scholar.
  - type: openapi
    path: semantic-scholar/openapi.yaml
---

# Conector Semantic Scholar

Consulta el grafo académico de [Semantic Scholar](https://api.semanticscholar.org/graph/v1/paper/search) mapeando cada artículo hacia [Publicación Científica](../concepts/scientific-publication.md).

## Uso CLI (`okf exec`)

```bash
okf exec connectors/semantic-scholar.md -param query="lithium salar uyuni" -param limit=5 -param offline=true
```
