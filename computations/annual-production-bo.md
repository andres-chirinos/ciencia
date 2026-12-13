---
type: Attested Computation
title: "Producción Científica Anual de Bolivia (2010–2026)"
description: "Cómputo SQL canónico en DuckDB sobre la tabla annual que reporta publicaciones totales, acceso abierto, tasa OA (%) y citas promedio por año para Bolivia (BO)."
tags:
  - bolivia
  - annual-trends
  - open-access
  - duckdb
  - attested
  - "TLP:CLEAR"
status: stable
runtime: "duckdb"
parameters:
  - name: year_from
    type: integer
    required: false
  - name: year_to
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
  - id: bolivia-annual-csv
    resource: "/data/bolivia_annual.csv"
    title: "Serie Anual de Producción Científica de Bolivia (CSV)"
x-odkn:
  labels:
    pref_label:
      es: "Producción Científica Anual de Bolivia (2010–2026)"
      en: "Bolivia Annual Scientific Production (2010–2026)"
  lineage:
    - relation: "prov:used"
      path: "/datasets/bolivia-annual.md"
  relations:
    - predicate: "dct:spatial"
      path: "/concepts/bolivia.md"
    - predicate: "skos:related"
      path: "/concepts/scientific-publication.md"
    - predicate: "skos:related"
      path: "/concepts/open-access.md"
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

Evalúa la evolución anual de [Publicación Científica](../concepts/scientific-publication.md) y su proporción en [Acceso Abierto](../concepts/open-access.md) para [Bolivia](../concepts/bolivia.md) a partir de la tabla `annual` del dataset [Serie Anual de Producción Científica](../datasets/bolivia-annual.md).[^bolivia-annual-csv] El recibo de ejecución (`executed_sql`, `row_count`, `columns`) se audita de forma determinista con [`sql_equality.py`](../attesters/sql_equality.py).

[^bolivia-annual-csv]: Distribución CSV `data/bolivia_annual.csv` cargada en DuckDB como vista `annual`.
