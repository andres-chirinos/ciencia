---
type: skos:Concept
title: Scientific Publication
description: Obra académica, artículo científico, ponencia o preprint indexado en bases bibliográficas abiertas.
tags: [publication, scholarly-article, bibliometrics]
status: stable
skos:
  - https://www.wikidata.org/wiki/Q591041
  - https://www.wikidata.org/wiki/Q13442814
exact_match:
  - https://www.wikidata.org/wiki/Q591041
generated:
  by: agent:biblio-okf/0.1
  at: "2026-11-29T16:00:00Z"
---

# Publicación Científica (`wd:Q591041`)

Unidad elemental del grafo bibliográfico normalizada en `biblio_okf.models.Work` bajo el tipo semántico `schema:ScholarlyArticle`.

## Identificadores y Deduplicación

1. **DOI** (Digital Object Identifier, normalizado en minúsculas sin prefijo `https://doi.org/`).
2. **arXiv ID** (identificador de preprint sin sufijo de versión `vN`).
3. **OpenAlex ID / PMID / SciELO PID** como anclas secundarias de co-referencia.
4. **Título normalizado + año** como respaldo determinista cuando no existe DOI ni arXiv ID.

## Conceptos Relacionados

* [Open Access](open-access.md) — Disponibilidad abierta e inmediata del texto completo.
* [Research Institution](research-institution.md) — Afiliaciones institucionales de las personas autoras.
* [Bolivia](bolivia.md) — Alcance geográfico `BO` para estudios nacionales.
