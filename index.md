---
okf_version: "0.4"
title: "Observatorio de Ciencia Abierta — Bolivia (Biblio-OKF)"
description: "Federated bibliographic connectors (OpenAlex, arXiv, Crossref, Semantic Scholar, Europe PMC, SciELO, ORCID), Bolivia scholarly datasets, attested DuckDB computations, and MCP server."
license: "CC-BY-4.0"
conformsTo: "https://openknowledge.org/okf/v0.4"
generated:
  by: "agent:biblio-okf/0.1"
  at: "2026-11-29T16:00:00Z"
---

# Observatorio de Ciencia Abierta — Bolivia (Biblio-OKF)

Bundle **Open Knowledge Format (OKF v0.4.1)** que integra búsqueda bibliográfica federada en 7 bases de datos científicas abiertas con analítica nacional reproducible sobre la producción científica de Bolivia (`country_code:BO`).

## Secciones del Bundle (Progressive Disclosure)

* [concepts](concepts/index.md) — Conceptos semánticos SKOS/Wikidata (Bolivia, Publicación Científica, Acceso Abierto, Institución de Investigación).
* [connectors](connectors/index.md) — Conectores ejecutables `dcat:DataService` (`okf-cli` + OpenAPI 3.1) para OpenAlex, arXiv, Crossref, Semantic Scholar, Europe PMC, SciELO, ORCID y búsqueda federada.
* [datasets](datasets/index.md) — Conjuntos de datos tabulares `dcat:Dataset` (Parquet/CSV + Frictionless `datapackage.yaml`) sobre producción científica boliviana.
* [computations](computations/index.md) — Cómputos atestados DuckDB (`Attested Computation`) para producción anual, ranking institucional y colaboración internacional.
* [metrics](metrics/index.md) — Indicadores KPI ejecutivos vinculados a los cómputos atestados.

## Artefactos Raíz

* [`llms.txt`](llms.txt) — Catálogo ultraligero OKF §14.6 para descubrimiento por agentes LLM.
* [`okf.yaml`](okf.yaml) — Configuración declarativa del runtime OKF (`duckdb`, `permissive`).
* [`log.md`](log.md) — Registro histórico append-only §9 de cosecha, contratos y verificación.
* [`mcp_config.example.json`](mcp_config.example.json) — Configuración MCP (`stdio` Python puro y Streamable HTTP vía `okf serve`).
