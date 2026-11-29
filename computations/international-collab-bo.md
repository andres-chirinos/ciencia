---
type: Attested Computation
title: Colaboración Científica Internacional de Bolivia
description: Cómputo SQL canónico en DuckDB sobre la tabla collaborations que mide publicaciones compartidas, tasa de acceso abierto y citación promedio por país socio.
tags: [bolivia, collaboration, international, duckdb, attested]
status: stable
runtime: duckdb
parameters:
  - name: limit
    type: integer
    required: false
executor:
  resource: src/biblio_okf/bolivia_analytics.py
  method: get_collaborations
  receipt: [executed_sql, row_count, columns]
attester:
  resource: okf-cli:attest
  canonical_sql_engine: duckdb
generated:
  by: agent:biblio-okf/0.1
  at: "2026-11-29T16:00:00Z"
sources:
  - id: bolivia-collaborations-table
    resource: data/bolivia_collaborations.parquet
    title: Colaboración Internacional Bolivia
---

# Computation

```sql
SELECT
  country_code,
  country_name,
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

## Semántica y Trazabilidad

Cuantifica la red de coautoría científica internacional de [Bolivia](../concepts/bolivia.md) por país socio y región geográfica.
