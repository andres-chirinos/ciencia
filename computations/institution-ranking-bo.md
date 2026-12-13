---
type: Attested Computation
title: "Ranking de Instituciones de Investigación de Bolivia"
description: "Cómputo SQL canónico en DuckDB sobre la tabla institutions para clasificar universidades y centros bolivianos con ROR ID por producción, tasa de acceso abierto e impacto."
tags:
  - bolivia
  - institutions
  - ranking
  - ror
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
  - id: bolivia-institutions-csv
    resource: "/data/bolivia_institutions.csv"
    title: "Instituciones Académicas y Científicas de Bolivia (CSV)"
x-odkn:
  labels:
    pref_label:
      es: "Ranking de Instituciones de Investigación de Bolivia"
      en: "Bolivian Research Institutions Ranking"
  lineage:
    - relation: "prov:used"
      path: "/datasets/bolivia-institutions.md"
  relations:
    - predicate: "dct:spatial"
      path: "/concepts/bolivia.md"
    - predicate: "skos:related"
      path: "/concepts/research-institution.md"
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

Agrega métricas bibliométricas por [Institución de Investigación](../concepts/research-institution.md) con sede en [Bolivia](../concepts/bolivia.md) sobre la vista `institutions` del dataset [Instituciones Académicas y Científicas de Bolivia](../datasets/bolivia-institutions.md).[^bolivia-institutions-csv] El recibo de ejecución se verifica de forma determinista con [`sql_equality.py`](../attesters/sql_equality.py).

[^bolivia-institutions-csv]: Distribución CSV `data/bolivia_institutions.csv` cargada en DuckDB como vista `institutions`.
