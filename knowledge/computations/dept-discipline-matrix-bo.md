---
type: Attested Computation
title: Matriz departamental por disciplina científica de Bolivia
description: Consulta SQL en DuckDB con LEFT JOIN preservando los 9 departamentos INE-DPA (01–09) y su
  especialización disciplinaria (RCA y acceso abierto).
tags:
- computation
- duckdb
- departments
- disciplines
- rca
- TLP:CLEAR
status: draft
runtime: duckdb
parameters:
- name: codigo_ine_dep
  type: string
  required: false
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
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: cls-depts-csv
  resource: /classifications/bolivia-departments/bolivia_departments.csv
  title: Clasificación de departamentos INE-DPA (01-09)
- id: ds-dept-disc-csv
  resource: /datasets/bolivia-dept-disciplines/bolivia_dept_disciplines.csv
  title: Matriz departamental de especialización disciplinaria
x-odkn:
  labels:
    pref_label:
      es: Matriz departamental por disciplina científica de Bolivia
      en: dept-discipline-matrix-bo
  lineage:
  - relation: prov:used
    path: /classifications/bolivia-departments.md
  - relation: prov:used
    path: /datasets/bolivia-dept-disciplines.md
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
  - predicate: skos:related
    path: /variables/rca-specialization.md
---

# Matriz departamental por disciplina científica de Bolivia

Cruza la clasificación oficial `bolivia_departments`[^cls-depts-csv] (cargada con `all_varchar=true` para preservar `01`–`09`) mediante `LEFT JOIN` contra `bolivia_dept_disciplines`[^ds-dept-disc-csv], ejecutada según la [guía de ejecución](../skills/run-duckdb.md) y verificable mediante `/attesters/sql_equality.py`.

# Computation

```sql
SELECT
  d.ine_dpa_code AS codigo_ine_dep,
  d.label_es AS department,
  d.sigla,
  m.field_id,
  m.field_name,
  COALESCE(m.works_count, 0) AS works_count,
  COALESCE(m.oa_works_count, 0) AS oa_works_count,
  COALESCE(m.oa_rate, 0.0) AS oa_rate,
  COALESCE(m.cited_by_count, 0) AS cited_by_count,
  COALESCE(m.dept_share_pct, 0.0) AS dept_share_pct,
  COALESCE(m.rca_index, 0.0) AS rca_index
FROM bolivia_departments AS d
LEFT JOIN dept_disciplines AS m
  ON d.ine_dpa_code = m.codigo_ine_dep
WHERE (@codigo_ine_dep IS NULL OR d.ine_dpa_code = @codigo_ine_dep)
ORDER BY d.ine_dpa_code ASC, works_count DESC
LIMIT @limit
```
