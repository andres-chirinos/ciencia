---
type: Rule
title: Regla de deduplicación federada de publicaciones
description: Establece la prioridad determinista de identificadores persistentes (DOI normalizado, arXiv
  ID, PMID y OpenAlex ID) para fusionar registros provenientes de múltiples servicios bibliográficos.
tags:
- rule
- deduplication
- provenance
- data-quality
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: federated-openapi
  resource: /services/federated-search/openapi.yaml
  title: Contrato OpenAPI del servicio de búsqueda federada
- id: openalex-openapi
  resource: /services/openalex/openapi.yaml
  title: Contrato OpenAPI de OpenAlex
x-odkn:
  labels:
    pref_label:
      es: Deduplicación federada de publicaciones
      en: Federated scholarly publication deduplication rule
  relations:
  - predicate: skos:related
    path: /concepts/scientific-publication.md
  - predicate: skos:related
    path: /datasets/bolivia-science-works.md
  - predicate: skos:related
    path: /rules/corroboracion-multifuente.md
---

# Regla de deduplicación federada de publicaciones

## Criterio determinista

Cuando el motor de búsqueda federada[^federated-openapi] integra resultados de OpenAlex[^openalex-openapi], Crossref, Europe PMC, SciELO Bolivia, arXiv, Semantic Scholar y ORCID:

1. **Clave primaria de fusión**: Se normaliza el DOI en minúsculas sin prefijo `https://doi.org/` ni sufijos de versión transitorios.
2. **Claves secundarias**: En ausencia de DOI se emplea `arxiv_id` normalizado (sin sufijo de versión), luego `pmid` y finalmente el par `(título normalizado, año)`.
3. **Cero descartes silenciosos**: Las columnas `sources`, `corroborated_sources` y `sources_count` preservan todas las fuentes que confirmaron la obra conforme a la [regla de corroboración multifuente](./corroboracion-multifuente.md).
