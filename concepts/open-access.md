---
type: Concept
title: "Acceso Abierto"
description: "Práctica y modelo de publicación científica que garantiza acceso libre, inmediato y sin barreras económicas ni legales al conocimiento académico."
tags:
  - open-access
  - open-science
  - oa
  - "TLP:CLEAR"
status: stable
generated:
  by: "agent:biblio-okf/0.1"
  at: "2026-11-29T16:00:00Z"
x-odkn:
  labels:
    pref_label:
      es: "Acceso Abierto"
      en: "Open Access"
    alt_label:
      es:
        - "OA"
        - "Acceso abierto científico"
      en:
        - "OA"
        - "Open Access Publishing"
  relations:
    - predicate: skos:exactMatch
      ref: wd:Q232932
    - predicate: skos:related
      path: /concepts/scientific-publication.md
---

# Acceso Abierto (`wd:Q232932`)

Indicador clave de apertura científica (`is_open_access` / `oa_rate`) evaluado en todas las fuentes federadas y series temporales de [Bolivia](bolivia.md).

## Criterios de Clasificación

- **OpenAlex / Unpaywall:** `open_access.is_oa = true` (`gold`, `green`, `hybrid`, `bronze`, `diamond`).
- **SciELO / Europe PMC / arXiv:** Repositorios y portales de acceso abierto nativo.
- **Semantic Scholar:** Presencia de `openAccessPdf.url`.
