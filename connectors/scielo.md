---
type: dcat:DataService
id: biblio-scielo-service
nature: api
title: Conector SciELO (Ciencia Abierta Latinoamericana y Bolivia)
description: Conector ejecutable para consultar artículos científicos en la red SciELO y SciELO Bolivia con respaldo automático vía filtro SciELO en OpenAlex.
license: CC-BY-4.0
conformsTo: https://openknowledge.org/okf/v0.4
tags: [scielo, latam, bolivia, open-access, connector]
status: stable
skos:
  - https://www.wikidata.org/wiki/Q7433757
  - https://www.wikidata.org/wiki/Q591041
sources:
  - https://search.scielo.org/
  - https://articlemeta.scielo.org/api/v1/
generated:
  by: agent:biblio-okf/0.1
  at: "2026-11-29T16:00:00Z"
contracts:
  - type: okf-cli
    binary: python3
    subcommand: scripts/run_scielo.py
    action: odrl:read
    inputs:
      - name: query
        flag: --query
        type: string
        required: true
        description: Términos de búsqueda en SciELO.
      - name: limit
        flag: --limit
        type: integer
        required: false
        description: Número máximo de resultados.
      - name: country
        flag: --country
        type: string
        required: false
        description: Código de país (ej. BO / bol).
      - name: year_from
        flag: --year-from
        type: integer
        required: false
        description: Año inicial de publicación.
      - name: year_to
        flag: --year-to
        type: integer
        required: false
        description: Año final de publicación.
      - name: open_access
        flag: --open-access
        type: boolean
        required: false
        description: Filtrar artículos en acceso abierto.
      - name: offline
        flag: --offline
        type: boolean
        required: false
        description: Usar caché y corpus offline curado.
      - name: format
        flag: --format
        type: string
        required: false
        description: Formato de salida (json, okf, bibtex).
    outputs:
      format: json
      concept: okf:SearchResponse
      description: Respuesta normalizada SearchResponse desde SciELO.
  - type: openapi
    path: scielo/openapi.yaml
---

# Conector SciELO

Integra la red regional [SciELO](https://search.scielo.org/) y SciELO Bolivia (`bol`), vinculando [Publicación Científica](../concepts/scientific-publication.md), [Acceso Abierto](../concepts/open-access.md) y [Bolivia](../concepts/bolivia.md).

## Uso CLI (`okf exec`)

```bash
okf exec connectors/scielo.md -param query="salud publica" -param country="BO" -param limit=5 -param offline=true
```
