---
type: Attested Computation
title: Producción científica anual de Bolivia
description: Consulta SQL sancionada en DuckDB para obtener la evolución anual de publicaciones, acceso
  abierto, citas y colaboración internacional de Bolivia.
tags:
- computation
- duckdb
- annual
- bolivia
- TLP:CLEAR
status: stable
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
  by: biblio-okf/0.1.0
  at: '2026-11-29T17:28:29Z'
sources:
- id: bolivia-annual-table
  resource: /datasets/bolivia-annual/bolivia_annual.csv
  title: Serie anual de producción científica de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Producción científica anual de Bolivia
      en: annual-production-bo
  lineage:
  - relation: prov:used
    path: /datasets/bolivia-annual.md
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
---

# Producción científica anual de Bolivia

Consulta sancionada sobre `Serie anual de producción científica de Bolivia`[^bolivia-annual-table], ejecutada en DuckDB conforme a la [guía de ejecución](../skills/run-duckdb.md) y verificable mediante `/attesters/sql_equality.py`.

# Computation

```sql
SELECT
  year,
  works_count,
  oa_works_count,
  closed_works_count,
  oa_rate,
  cited_by_count,
  avg_citations,
  intl_collab_works,
  intl_collab_rate,
  active_institutions
FROM annual
WHERE year >= @year_from
  AND year <= @year_to
ORDER BY year ASC
```
