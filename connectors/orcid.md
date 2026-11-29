---
type: dcat:DataService
id: biblio-orcid-service
nature: api
title: Conector ORCID (Investigadores y Afiliaciones)
description: Conector ejecutable para consultar perfiles de personas investigadoras, identificadores ORCID iD y afiliaciones institucionales (ej. country:BO).
license: CC-BY-4.0
conformsTo: https://openknowledge.org/okf/v0.4
tags: [orcid, researchers, affiliations, connector]
status: stable
skos:
  - https://www.wikidata.org/wiki/Q51044
  - https://www.wikidata.org/wiki/Q31855
sources:
  - https://pub.orcid.org/v3.0/expanded-search/
generated:
  by: agent:biblio-okf/0.1
  at: "2026-11-29T16:00:00Z"
contracts:
  - type: okf-cli
    binary: python3
    subcommand: scripts/run_orcid.py
    action: odrl:read
    inputs:
      - name: query
        flag: --query
        type: string
        required: true
        description: Nombre, tema o afiliación en ORCID.
      - name: limit
        flag: --limit
        type: integer
        required: false
        description: Número máximo de perfiles Researcher.
      - name: country
        flag: --country
        type: string
        required: false
        description: Código de país (ej. BO).
      - name: year_from
        flag: --year-from
        type: integer
        required: false
        description: Parámetro CLI compatible (ignorado en perfiles ORCID).
      - name: year_to
        flag: --year-to
        type: integer
        required: false
        description: Parámetro CLI compatible (ignorado en perfiles ORCID).
      - name: open_access
        flag: --open-access
        type: boolean
        required: false
        description: Parámetro CLI compatible.
      - name: offline
        flag: --offline
        type: boolean
        required: false
        description: Usar caché local y perfiles curados offline.
      - name: format
        flag: --format
        type: string
        required: false
        description: Formato de salida (json, okf, bibtex).
    outputs:
      format: json
      concept: okf:SearchResponse
      description: Respuesta normalizada SearchResponse con lista de Researcher.
  - type: openapi
    path: orcid/openapi.yaml
---

# Conector ORCID

Consulta la API pública [ORCID v3.0](https://pub.orcid.org/v3.0/expanded-search/) devolviendo perfiles `Researcher` vinculados con [Institución de Investigación](../concepts/research-institution.md) y [Bolivia](../concepts/bolivia.md).

## Uso CLI (`okf exec`)

```bash
okf exec connectors/orcid.md -param query="UMSA" -param country="BO" -param limit=5 -param offline=true
```
