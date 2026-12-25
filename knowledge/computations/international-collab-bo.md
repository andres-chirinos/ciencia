---
type: Attested Computation
title: Colaboración científica internacional de Bolivia
description: Consulta SQL sancionada en DuckDB para resumir coautorías internacionales de Bolivia por
  país socio, región y participación porcentual.
tags:
- computation
- duckdb
- collaboration
- bolivia
- TLP:CLEAR
status: stable
runtime: duckdb
parameters:
- name: limit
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
  at: '2026-12-25T01:37:20Z'
sources:
- id: bolivia-collaborations-table
  resource: /datasets/bolivia-collaborations/bolivia_collaborations.csv
  title: Red de colaboración internacional de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Colaboración científica internacional de Bolivia
      en: international-collab-bo
  lineage:
  - relation: prov:used
    path: /datasets/bolivia-collaborations.md
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
---

# Colaboración científica internacional de Bolivia

Consulta sancionada sobre `Red de colaboración internacional de Bolivia`[^bolivia-collaborations-table], ejecutada en DuckDB conforme a la [guía de ejecución](../skills/run-duckdb.md) y verificable mediante `/attesters/sql_equality.py`.

# Computation

```sql
SELECT
  country_code,
  country_name,
  region_code,
  region,
  shared_works_count,
  oa_shared_works_count,
  oa_rate,
  cited_by_count,
  avg_citations,
  share_of_intl_pct,
  top_shared_discipline
FROM collaborations
ORDER BY shared_works_count DESC
LIMIT @limit
```
