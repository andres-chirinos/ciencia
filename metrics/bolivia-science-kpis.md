---
type: Metric
title: Indicadores Nacionales de Ciencia Abierta — Bolivia (KPIs)
description: Definición métrica agregada de producción científica, tasa de acceso abierto, desempeño institucional y coautoría internacional de Bolivia respaldada por tres cómputos atestados DuckDB.
tags: [bolivia, kpis, open-science, bibliometrics, metric]
status: stable
generated:
  by: agent:biblio-okf/0.1
  at: "2026-11-29T16:00:00Z"
sources:
  - id: annual-production-comp
    resource: computations/annual-production-bo.md
    title: Producción Científica Anual de Bolivia
  - id: institution-ranking-comp
    resource: computations/institution-ranking-bo.md
    title: Ranking de Instituciones de Investigación de Bolivia
  - id: international-collab-comp
    resource: computations/international-collab-bo.md
    title: Colaboración Científica Internacional de Bolivia
---

# Definición

Este documento `Metric` consolida los indicadores ejecutivos del Observatorio de Ciencia Abierta de [Bolivia](../concepts/bolivia.md) mediante tres cómputos SQL atestados y ejecutables en DuckDB:

1. **Evolución Anual y Acceso Abierto (`total_works`, `oa_rate`):** calculado por [Producción Científica Anual de Bolivia](../computations/annual-production-bo.md).
2. **Productividad e Impacto Institucional (`works_count`, `avg_citations`, `h_index_est`):** calculado por [Ranking de Instituciones de Investigación de Bolivia](../computations/institution-ranking-bo.md).
3. **Colaboración Internacional (`intl_collab_rate`, `shared_works_count`):** calculado por [Colaboración Científica Internacional de Bolivia](../computations/international-collab-bo.md).

# Regla de Consumo

Los clientes MCP y el dashboard analítico DEBEN consultar estos indicadores a través de `BoliviaScienceAnalytics` o la herramienta MCP `bolivia_science_query` (`preset: summary | annual_trends | institutions | collaborations`) o mediante SQL de solo lectura atestado.
