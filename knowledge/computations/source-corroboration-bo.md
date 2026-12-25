---
type: Attested Computation
title: Corroboración multifuente y cobertura SciELO Bolivia
description: Consulta SQL en DuckDB que audita la cobertura y tasa de corroboración de las 7 fuentes bibliográficas
  junto con el desglose de obras corroboradas y SciELO Bolivia en el corpus.
tags:
- computation
- duckdb
- sources
- corroboration
- scielo
- TLP:CLEAR
status: draft
runtime: duckdb
parameters:
- name: min_sources
  type: integer
  required: false
executor:
  resource: /skills/run-duckdb.md
  receipt:
  - executed_sql
  - row_count
  - columns
attester:
  resource: /attesters/sql_equality.py
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: ds-works-src-csv
  resource: /datasets/bolivia-science-works/bolivia_works.csv
  title: Corpus de publicaciones científicas de Bolivia
- id: ds-src-cov-csv
  resource: /datasets/bolivia-source-coverage/bolivia_source_coverage.csv
  title: Cobertura por fuente bibliográfica de Bolivia
- id: cls-bib-src-csv
  resource: /classifications/bibliographic-sources/bibliographic_sources.csv
  title: Clasificación de fuentes bibliográficas federadas
x-odkn:
  labels:
    pref_label:
      es: Corroboración multifuente y cobertura SciELO Bolivia
      en: source-corroboration-bo
  lineage:
  - relation: prov:used
    path: /datasets/bolivia-science-works.md
  - relation: prov:used
    path: /datasets/bolivia-source-coverage.md
  - relation: prov:used
    path: /classifications/bibliographic-sources.md
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
  - predicate: skos:related
    path: /rules/corroboracion-multifuente.md
---

# Corroboración multifuente y cobertura SciELO Bolivia

Contrasta `bolivia_source_coverage`[^ds-src-cov-csv] y la clasificación `bibliographic_sources`[^cls-bib-src-csv] frente a los registros individuales de `bolivia_works`[^ds-works-src-csv], verificando la tasa de corroboración multifuente y el aporte de SciELO Bolivia bajo la [guía de ejecución](../skills/run-duckdb.md).

# Computation

```sql
WITH corpus_stats AS (
  SELECT
    COUNT(*) AS corpus_total,
    SUM(CASE WHEN sources_count >= COALESCE(@min_sources, 2) THEN 1 ELSE 0 END) AS corpus_corroborated,
    SUM(CASE WHEN is_scielo_bolivia THEN 1 ELSE 0 END) AS scielo_bolivia_works
  FROM works
)
SELECT
  b.code AS source_code,
  b.label_es AS source_label_es,
  b.source_role,
  sc.harvest_status,
  sc.works_total,
  sc.unique_works_count,
  sc.corroborated_works_count,
  sc.corroboration_rate,
  sc.oa_rate,
  sc.with_doi_pct,
  sc.with_orcid_pct,
  cs.corpus_total,
  cs.corpus_corroborated,
  cs.scielo_bolivia_works
FROM bibliographic_sources AS b
LEFT JOIN source_coverage AS sc
  ON b.code = sc.source_code
CROSS JOIN corpus_stats AS cs
ORDER BY sc.works_total DESC
```
