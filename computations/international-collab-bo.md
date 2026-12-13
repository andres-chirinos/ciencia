---
type: Attested Computation
title: "Colaboración Científica Internacional de Bolivia"
description: "Cómputo SQL canónico en DuckDB sobre la tabla collaborations que mide publicaciones compartidas, tasa de acceso abierto y citación promedio por país socio."
tags:
  - bolivia
  - collaboration
  - international
  - duckdb
  - attested
  - "TLP:CLEAR"
status: stable
runtime: "duckdb"
parameters:
  - name: limit
    type: integer
    required: false
executor:
  resource: "/src/biblio_okf/bolivia_analytics.py"
  receipt:
    - executed_sql
    - row_count
    - columns
attester:
  resource: "/attesters/sql_equality.py"
generated:
  by: "agent:biblio-okf/0.1"
  at: "2026-11-29T16:00:00Z"
sources:
  - id: bolivia-collaborations-csv
    resource: "/data/bolivia_collaborations.csv"
    title: "Colaboraciones Científicas Internacionales de Bolivia (CSV)"
x-odkn:
  labels:
    pref_label:
      es: "Colaboración Científica Internacional de Bolivia"
      en: "Bolivia International Scientific Collaboration"
  lineage:
    - relation: "prov:used"
      path: "/datasets/bolivia-collaborations.md"
  relations:
    - predicate: "dct:spatial"
      path: "/concepts/bolivia.md"
    - predicate: "skos:related"
      path: "/concepts/scientific-publication.md"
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

Cuantifica la red de coautoría científica internacional de [Bolivia](../concepts/bolivia.md) por país socio y macro-región geográfica a partir de la vista `collaborations` del dataset [Colaboraciones Científicas Internacionales de Bolivia](../datasets/bolivia-collaborations.md).[^bolivia-collaborations-csv] El recibo de ejecución se verifica de forma determinista con [`sql_equality.py`](../attesters/sql_equality.py).

[^bolivia-collaborations-csv]: Distribución CSV `data/bolivia_collaborations.csv` cargada en DuckDB como vista `collaborations`.
