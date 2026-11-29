---
type: dcat:DataService
id: biblio-federated-search-service
nature: api
title: Conector de Búsqueda Bibliográfica Federada (7 Fuentes)
description: Orquestador paralelo multi-fuente que consulta simultáneamente OpenAlex, arXiv, Crossref, Semantic Scholar, Europe PMC, SciELO y ORCID con deduplicación determinista y fusión de metadatos.
license: CC-BY-4.0
conformsTo: https://openknowledge.org/okf/v0.4
tags: [federated-search, deduplication, open-science, connector]
status: stable
skos:
  - https://www.wikidata.org/wiki/Q591041
  - https://www.wikidata.org/wiki/Q232932
sources:
  - https://api.openalex.org/works
  - https://export.arxiv.org/api/query
  - https://api.crossref.org/works
  - https://api.semanticscholar.org/graph/v1/paper/search
  - https://www.ebi.ac.uk/europepmc/webservices/rest/search
  - https://search.scielo.org/
  - https://pub.orcid.org/v3.0/expanded-search/
generated:
  by: agent:biblio-okf/0.1
  at: "2026-11-29T16:00:00Z"
contracts:
  - type: okf-cli
    binary: python3
    subcommand: scripts/run_federated.py
    action: odrl:read
    inputs:
      - name: query
        flag: --query
        type: string
        required: true
        description: Consulta bibliográfica federada.
      - name: sources
        flag: --sources
        type: string
        required: false
        description: Lista separada por comas de fuentes (openalex,arxiv,crossref,semantic_scholar,europepmc,scielo,orcid).
      - name: limit
        flag: --limit
        type: integer
        required: false
        description: Límite máximo de resultados por fuente.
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
        description: Filtrar solo publicaciones de acceso abierto.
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
      description: Respuesta federada deduplicada SearchResponse.
  - type: openapi
    path: federated-search/openapi.yaml
---

# Conector de Búsqueda Federada

Ejecuta consultas paralelas sobre los conectores individuales:
* [OpenAlex](openalex.md)
* [arXiv](arxiv.md)
* [Crossref](crossref.md)
* [Semantic Scholar](semantic-scholar.md)
* [Europe PMC](europepmc.md)
* [SciELO](scielo.md)
* [ORCID](orcid.md)

Consolida los resultados deduplicando por DOI, arXiv ID y título normalizado+año hacia [Publicación Científica](../concepts/scientific-publication.md).

## Uso CLI (`okf exec`)

```bash
okf exec connectors/federated-search.md -param query="biodiversidad bolivia" -param sources="openalex,scielo,europepmc" -param offline=true
```
