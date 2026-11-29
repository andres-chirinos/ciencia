---
type: dcat:DataService
id: biblio-openalex-service
nature: api
title: Conector OpenAlex (Obras Científicas y Afiliaciones)
description: Conector ejecutable para buscar publicaciones académicas, reconstruir resúmenes desde abstract_inverted_index y filtrar por país (BO) y acceso abierto en OpenAlex.
license: CC-BY-4.0
conformsTo: https://openknowledge.org/okf/v0.4
tags: [openalex, bibliometrics, open-science, connector]
status: stable
skos:
  - https://www.wikidata.org/wiki/Q107507571
  - https://www.wikidata.org/wiki/Q591041
sources:
  - https://api.openalex.org/works
generated:
  by: agent:biblio-okf/0.1
  at: "2026-11-29T16:00:00Z"
contracts:
  - type: okf-cli
    binary: python3
    subcommand: scripts/run_openalex.py
    action: odrl:read
    inputs:
      - name: query
        flag: --query
        type: string
        required: true
        description: Términos de búsqueda bibliográfica.
      - name: limit
        flag: --limit
        type: integer
        required: false
        description: Número máximo de resultados (por defecto 10).
      - name: country
        flag: --country
        type: string
        required: false
        description: Código de país ISO alpha-2 (ej. BO).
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
        description: Filtrar solo obras en acceso abierto.
      - name: offline
        flag: --offline
        type: boolean
        required: false
        description: Usar caché local y respaldo curado sin red.
      - name: format
        flag: --format
        type: string
        required: false
        description: Formato de salida (json, okf, bibtex).
    outputs:
      format: json
      concept: okf:SearchResponse
      description: Respuesta normalizada SearchResponse con lista de Work.
  - type: openapi
    path: openalex/openapi.yaml
---

# Conector OpenAlex

Consulta el catálogo abierto [OpenAlex](https://api.openalex.org/works) normalizando cada registro hacia [Publicación Científica](../concepts/scientific-publication.md) en formatos JSON, OKF Markdown o BibTeX.

## Uso CLI (`okf exec`)

```bash
okf exec connectors/openalex.md -param query="litio bolivia" -param limit=5 -param offline=true
```
