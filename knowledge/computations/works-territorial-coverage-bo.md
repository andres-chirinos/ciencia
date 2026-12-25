---
type: Attested Computation
title: Cobertura territorial del corpus con preservación explícita 1:0
description: Consulta SQL en DuckDB con LEFT JOIN entre publicaciones verificadas y el crosswalk departamental
  INE-DPA, preservando explícitamente las 164 obras nacionales 1:0.
tags:
- computation
- duckdb
- territorio
- ine-dpa
- crosswalk
- TLP:CLEAR
status: draft
runtime: duckdb
parameters:
- name: year_from
  type: integer
  required: false
- name: year_to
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
- id: ds-works-terr-csv
  resource: /datasets/bolivia-science-works/bolivia_works.csv
  title: Corpus de publicaciones científicas de Bolivia
- id: cw-ine-terr-csv
  resource: /crosswalks/ciencia-departamentos-a-ine-dpa/ciencia_departamentos_a_ine_dpa.csv
  title: Crosswalk departamental Ciencia Bolivia a INE-DPA
x-odkn:
  labels:
    pref_label:
      es: Cobertura territorial del corpus con preservación explícita 1:0
      en: works-territorial-coverage-bo
  lineage:
  - relation: prov:used
    path: /datasets/bolivia-science-works.md
  - relation: prov:used
    path: /crosswalks/ciencia-departamentos-a-ine-dpa.md
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
  - predicate: skos:related
    path: /rules/cobertura-territorial-nacional.md
---

# Cobertura territorial del corpus con preservación explícita 1:0

Ejecuta un `LEFT JOIN` entre `bolivia_works`[^ds-works-terr-csv] y `ciencia_departamentos_a_ine_dpa`[^cw-ine-terr-csv] (cargado con `all_varchar=true` para preservar `01`–`09`), contabilizando las 341 obras departamentales `1:1` junto con las 164 obras nacionales `1:0` sin descartar ninguna fila conforme a [cobertura-territorial-nacional](../rules/cobertura-territorial-nacional.md).

# Computation

```sql
SELECT
  w.department AS raw_department,
  COALESCE(cw.target_code, '') AS codigo_ine_dep,
  COALESCE(cw.cardinality, '1:0') AS cardinality,
  COALESCE(cw.rule_ref, '') AS rule_ref,
  COUNT(*) AS works_count,
  SUM(CASE WHEN w.is_open_access THEN 1 ELSE 0 END) AS oa_works_count,
  SUM(CASE WHEN w.sources_count >= 2 THEN 1 ELSE 0 END) AS corroborated_works_count,
  SUM(w.cited_by_count) AS total_citations
FROM works AS w
LEFT JOIN ciencia_departamentos_a_ine_dpa AS cw
  ON w.department = cw.source_code
WHERE (@year_from IS NULL OR w.year >= @year_from)
  AND (@year_to IS NULL OR w.year <= @year_to)
GROUP BY w.department, cw.target_code, cw.cardinality, cw.rule_ref
ORDER BY codigo_ine_dep ASC, works_count DESC
```
