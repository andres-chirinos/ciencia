---
type: Attested Computation
title: Ranking de Instituciones de Investigación de Bolivia
description: Cómputo SQL canónico en DuckDB sobre la tabla institutions para clasificar universidades y centros bolivianos con ROR ID por producción, tasa de acceso abierto e impacto.
tags: [bolivia, institutions, ranking, ror, duckdb, attested]
status: stable
runtime: duckdb
parameters:
  - name: limit
    type: integer
    required: false
executor:
  resource: src/biblio_okf/bolivia_analytics.py
  method: get_institutions
  receipt: [executed_sql, row_count, columns]
attester:
  resource: okf-cli:attest
  canonical_sql_engine: duckdb
generated:
  by: agent:biblio-okf/0.1
  at: "2026-11-29T16:00:00Z"
sources:
  - id: bolivia-institutions-table
    resource: data/bolivia_institutions.parquet
    title: Instituciones Bolivianas de Investigación
---

# Computation

```sql
SELECT
  rank,
  institution_id,
  name,
  short_name,
  ror_id,
  city,
  department,
  institution_type,
  works_count,
  oa_works_count,
  oa_rate,
  cited_by_count,
  avg_citations,
  h_index_est,
  top_discipline
FROM institutions
ORDER BY works_count DESC
LIMIT @limit
```

## Semántica y Trazabilidad

Agrega métricas bibliométricas por [Institución de Investigación](../concepts/research-institution.md) con sede en [Bolivia](../concepts/bolivia.md).
