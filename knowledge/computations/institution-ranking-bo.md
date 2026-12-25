---
type: Attested Computation
title: Ranking de instituciones científicas de Bolivia
description: Consulta SQL sancionada en DuckDB para ordenar instituciones bolivianas por volumen de publicaciones,
  citas, acceso abierto e índice h estimado.
tags:
- computation
- duckdb
- institutions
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
- id: bolivia-institutions-table
  resource: /datasets/bolivia-institutions/bolivia_institutions.csv
  title: Directorio de instituciones científicas de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Ranking de instituciones científicas de Bolivia
      en: institution-ranking-bo
  lineage:
  - relation: prov:used
    path: /datasets/bolivia-institutions.md
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
---

# Ranking de instituciones científicas de Bolivia

Consulta sancionada sobre `Directorio de instituciones científicas de Bolivia`[^bolivia-institutions-table], ejecutada en DuckDB conforme a la [guía de ejecución](../skills/run-duckdb.md) y verificable mediante `/attesters/sql_equality.py`.

# Computation

```sql
SELECT
  rank,
  institution_id,
  name,
  short_name,
  department,
  codigo_ine_dep,
  institution_type,
  works_count,
  oa_works_count,
  oa_rate,
  cited_by_count,
  avg_citations,
  h_index_est,
  intl_collab_rate,
  orcid_researchers_count,
  top_discipline
FROM institutions
ORDER BY works_count DESC
LIMIT @limit
```
