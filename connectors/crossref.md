---
type: dcat:DataService
id: biblio-crossref-service
nature: api
title: Conector Crossref (DOIs y Metadatos Editoriales)
description: Conector ejecutable para consultar obras y resolver DOIs en Crossref REST API con extracción de licencias, revistas y conteo de referencias.
license: CC-BY-4.0
conformsTo: https://openknowledge.org/okf/v0.4
tags: [crossref, doi, metadata, connector]
status: stable
skos:
  - https://www.wikidata.org/wiki/Q5188229
  - https://www.wikidata.org/wiki/Q591041
sources:
  - https://api.crossref.org/works
generated:
  by: agent:biblio-okf/0.1
  at: "2026-11-29T16:00:00Z"
contracts:
  - type: okf-cli
    binary: python3
    subcommand: scripts/run_crossref.py
    action: odrl:read
    inputs:
      - name: query
        flag: --query
        type: string
        required: true
        description: Consulta bibliográfica o DOI en Crossref.
      - name: limit
        flag: --limit
        type: integer
        required: false
        description: Número máximo de resultados.
      - name: country
        flag: --country
        type: string
        required: false
        description: Código de país opcional.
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
        description: Filtrar solo obras en acceso abierto.
      - name: offline
        flag: --offline
        type: boolean
        required: false
        description: Usar caché y respaldo local sin red.
      - name: format
        flag: --format
        type: string
        required: false
        description: Formato de salida (json, okf, bibtex).
    outputs:
      format: json
      concept: okf:SearchResponse
      description: Respuesta normalizada SearchResponse desde Crossref.
  - type: openapi
    path: crossref/openapi.yaml
---

# Conector Crossref

Consulta metadatos oficiales de registro DOI en [Crossref](https://api.crossref.org/works) hacia el modelo [Publicación Científica](../concepts/scientific-publication.md).

## Uso CLI (`okf exec`)

```bash
okf exec connectors/crossref.md -param query="andes climate bolivia" -param limit=5 -param offline=true
```
