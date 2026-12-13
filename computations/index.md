# Cómputos Atestados DuckDB (`Attested Computation`)

Consultas SQL canónicas verificables bajo **OKF v0.3 §10** y **ODKN v0.4**, ejecutadas sobre las vistas DuckDB en memoria de `BoliviaScienceAnalytics` (`src/biblio_okf/bolivia_analytics.py`) y verificadas por el atestador determinista [`sql_equality.py`](../attesters/sql_equality.py):

* [Producción Científica Anual de Bolivia (2010–2026)](annual-production-bo.md) — Serie anual de producción científica boliviana, tasa de acceso abierto y citación.
* [Ranking de Instituciones de Investigación de Bolivia](institution-ranking-bo.md) — Ranking de universidades y centros de investigación de Bolivia por volumen, citas y acceso abierto.
* [Colaboración Científica Internacional de Bolivia](international-collab-bo.md) — Ranking de países socios en coautoría científica internacional con Bolivia.
