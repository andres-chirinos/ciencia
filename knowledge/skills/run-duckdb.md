---
type: Skill
title: Ejecución reproducible de cómputos en DuckDB
description: Procedimiento estándar offline para cargar las tablas CSV/Parquet del paquete en DuckDB en
  memoria, ejecutar los SQL sancionados y producir recibos verificables por el attester.
tags:
- skill
- duckdb
- reproducibility
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: sql-attester
  resource: /attesters/sql_equality.py
  title: Atestiguador determinista de igualdad SQL
x-odkn:
  labels:
    pref_label:
      es: Ejecución en DuckDB
      en: DuckDB reproducible computation runbook
  relations:
  - predicate: skos:related
    path: /computations/annual-production-bo.md
  - predicate: skos:related
    path: /computations/dept-discipline-matrix-bo.md
  - predicate: skos:related
    path: /rules/cobertura-territorial-nacional.md
---

# Ejecución reproducible de cómputos en DuckDB

## Procedimiento

1. Abrir una conexión DuckDB aislada en memoria (`:memory:`).
2. Cargar las distribuciones locales de `datasets/<slug>/bolivia_*.parquet` (o `.csv`), así como `classifications/<slug>/*.csv` y `crosswalks/<slug>/*.csv`, empleando `all_varchar=true` al leer clasificaciones o crosswalks con códigos de cero inicial (`01`..`09`).
3. Deshabilitar acceso externo (`SET enable_external_access = false`) antes de ejecutar la consulta sancionada.
4. Capturar el recibo (`executed_sql`, `row_count`, `columns`) y validarlo con `/attesters/sql_equality.py`[^sql-attester].
