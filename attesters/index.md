# Atestadores Deterministas (`attesters/`)

Verificadores deterministas (sin modelos de lenguaje ni llamadas de red) conformes a **OKF v0.3 §10** y **ODKN v0.4** para auditar recibos de ejecución producidos por `BoliviaScienceAnalytics` (`src/biblio_okf/bolivia_analytics.py`):

* [`sql_equality.py`](sql_equality.py) — Atestador SQL determinista para DuckDB que valida igualdad canónica entre el SQL sancionado en cada [`Attested Computation`](../computations/index.md) y `receipt["executed_sql"]`, además de la integridad estructural de `row_count`, `columns` y (cuando se proporciona) el valor reportado.
