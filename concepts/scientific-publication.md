---
type: Concept
title: "Publicación Científica"
description: "Obra académica, artículo científico, ponencia o preprint indexado en bases bibliográficas abiertas."
tags:
  - publication
  - scholarly-article
  - bibliometrics
  - "TLP:CLEAR"
status: stable
generated:
  by: "agent:biblio-okf/0.1"
  at: "2026-11-29T16:00:00Z"
x-odkn:
  labels:
    pref_label:
      es: "Publicación Científica"
      en: "Scientific Publication"
    alt_label:
      es:
        - "Artículo científico"
        - "Obra académica"
        - "Preprint"
      en:
        - "Scholarly Article"
        - "Academic Paper"
        - "Preprint"
  relations:
    - predicate: skos:exactMatch
      ref: wd:Q591041
    - predicate: skos:relatedMatch
      ref: wd:Q13442814
    - predicate: skos:related
      path: /concepts/open-access.md
    - predicate: skos:related
      path: /concepts/research-institution.md
---

# Publicación Científica (`wd:Q591041`)

Unidad elemental del grafo bibliográfico normalizada en `biblio_okf.models.Work` bajo el tipo semántico `schema:ScholarlyArticle`.

## Identificadores y Deduplicación

1. **DOI** (Digital Object Identifier, normalizado en minúsculas sin prefijo `https://doi.org/`).
2. **arXiv ID** (identificador de preprint sin sufijo de versión `vN`).
3. **OpenAlex ID / PMID / SciELO PID** como anclas secundarias de co-referencia.
4. **Título normalizado + año** como respaldo determinista cuando no existe DOI ni arXiv ID.

## Conceptos Relacionados

* [Acceso Abierto](open-access.md) — Disponibilidad abierta e inmediata del texto completo.
* [Institución de Investigación](research-institution.md) — Afiliaciones institucionales de las personas autoras.
* [Bolivia](bolivia.md) — Alcance geográfico `BO` para estudios nacionales.
