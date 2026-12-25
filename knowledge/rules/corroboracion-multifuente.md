---
type: Rule
title: Regla de corroboración multifuente de publicaciones
description: Define los criterios de cruce y confirmación de publicaciones bolivianas entre OpenAlex,
  Crossref, Europe PMC, SciELO Bolivia, arXiv, Semantic Scholar y ORCID sin descartes silenciosos.
tags:
- rule
- corroboration
- provenance
- multisource
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: source-cov-dp
  resource: /datasets/bolivia-source-coverage/datapackage.yaml
  title: Contrato Frictionless de cobertura por fuente bibliográfica
- id: bib-sources-dp
  resource: /classifications/bibliographic-sources/datapackage.yaml
  title: Contrato Frictionless de la clasificación de fuentes bibliográficas
- id: works-dp-corr
  resource: /datasets/bolivia-science-works/datapackage.yaml
  title: Contrato Frictionless de publicaciones científicas de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Corroboración multifuente
      en: Multi-source scholarly corroboration rule
  relations:
  - predicate: skos:related
    path: /datasets/bolivia-source-coverage.md
  - predicate: skos:related
    path: /classifications/bibliographic-sources.md
  - predicate: skos:related
    path: /variables/corroboration-count.md
  - predicate: skos:related
    path: /rules/deduplicacion-federada.md
---

# Regla de corroboración multifuente de publicaciones

## Principio de verificación cruzada

Cada obra verificada de `bolivia_works`[^works-dp-corr] se contrasta contra los siete catálogos controlados en [bibliographic-sources](../classifications/bibliographic-sources.md)[^bib-sources-dp] y sintetizados en [bolivia-source-coverage](../datasets/bolivia-source-coverage.md)[^source-cov-dp]:

1. **Conteo de corroboración (`sources_count`)**: Registra el número de fuentes independientes (`>= 1`) que confirman el mismo registro por identificador persistente (DOI, arXiv ID, PMID/PMCID) o coincidencia normalizada. En el corte actual, **340 de 505 obras (`67.33%`)** están corroboradas por `>= 2` fuentes.
2. **Fuentes regionales y de preimpresión**: Las obras exclusivas de SciELO Bolivia (`is_scielo_bolivia = true`, 86 artículos 100% acceso abierto diamante) o arXiv (51 preimpresiones limpias) se preservan íntegras aun cuando `sources_count = 1`, reflejando la cobertura regional fuera de índices globales.
3. **Enriquecimiento ORCID y financiadores**: Los campos `orcid_count`, `pmcid`, `funder_names` y `license` se consolidan desde ORCID, Crossref, Europe PMC y OpenAlex sin sobrescribir evidencia verificada.
