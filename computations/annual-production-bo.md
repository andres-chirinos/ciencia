---
type: Attested Computation
title: Producción Científica Anual de Bolivia (2010–2026)
description: Cómputo SQL canónico en DuckDB sobre la tabla annual que reporta publicaciones totales, acceso abierto, tasa OA (%) y citas promedio por año para Bolivia (BO).
tags: [bolivia, annual-trends, open-access, duckdb, attested]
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
  resource: src/biblio_okf/bolivia_analytics.py
  method: get_annual_trends
  receipt: [executed_sql, row_count, columns]
attester:
  resource: okf-cli:attest
  canonical_sql_engine: duckdb
generated:
  by: agent:biblio-okf/0.1
  at: "2026-11-29T16:00:00Z"
sources:
  - id: bolivia-annual-table
    resource: data/bolivia_annual.parquet
    title: Serie Anual Producción Científica Bolivia
---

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

## Semántica y Trazabilidad

Evalúa la evolución anual de [Publicación Científica](../concepts/scientific-publication.md) y su proporción en [Acceso Abierto](../concepts/open-access.md) dentro del corpus boliviano (`annual`).
