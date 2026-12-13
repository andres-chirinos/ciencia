---
okf_version: "0.3"
title: "Ciencia Abierta Bolivia"
description: "Catálogo federado ODKN (OKF v0.3 / ODKN v0.4) de producción científica boliviana con conectores bibliográficos, datasets con contratos verificables, cómputos atestiguados y analítica reproducible."
license: "CC-BY-4.0"
x-odkn:
  base_uri: https://andres-chirinos.github.io/ciencia/
  tlp_ceiling: TLP:CLEAR
  prefixes:
    ciencia: https://andres-chirinos.github.io/ciencia/
    dct: http://purl.org/dc/terms/
    dcat: http://www.w3.org/ns/dcat#
    skos: http://www.w3.org/2004/02/skos/core#
    prov: http://www.w3.org/ns/prov#
    wd: https://www.wikidata.org/wiki/
    ror: https://ror.org/
  trust_policy: gradual
---

# Ciencia Abierta Bolivia

Catálogo federado de conocimiento abierto conforme con **OKF v0.3** y **ODKN v0.4** que integra conectores bibliográficos multi-fuente con analítica nacional reproducible sobre la producción científica de Bolivia (`country_code:BO`).

## Secciones del Bundle (Capa 1 — Conocimiento y Contratos)

* [Conceptos semánticos](concepts/index.md) — Taxonomía SKOS y anclas Wikidata (Bolivia, Publicación Científica, Acceso Abierto, Institución de Investigación).
* [Conjuntos de datos](datasets/index.md) — 5 datasets tabulares con contratos Frictionless `datapackage.yaml`, cobertura temporal/espacial y linaje verificable (`bolivia-annual`, `bolivia-science-works`, `bolivia-institutions`, `bolivia-collaborations`, `bolivia-topics`).
* [Conectores bibliográficos](connectors/index.md) — 8 nodos `API Endpoint` con contratos OpenAPI 3.1 y descriptores de acceso Capa 2 para OpenAlex, arXiv, Crossref, Semantic Scholar, Europe PMC, SciELO, ORCID y búsqueda federada.
* [Cómputos atestados](computations/index.md) — 3 cómputos SQL atestados en DuckDB (`Attested Computation`) para producción anual, ranking institucional y colaboración internacional.
* [Métricas e indicadores](metrics/index.md) — Definición ejecutiva de indicadores KPI de ciencia boliviana derivada de los cómputos atestados.
* [Atestadores determinísticos](attesters/index.md) — Verificador determinístico de recibos SQL (`attesters/sql_equality.py`) para cómputos atestados.

## Gobernanza, Descubrimiento y Artefactos Raíz

* [`log.md`](log.md) — Registro histórico cronológico (más reciente primero) de migraciones, cosecha, contratos y verificación.
* [`.odkn/manifest.json`](.odkn/manifest.json) — Manifiesto de descubrimiento de sidecars Capa 2 (`.odkn/access/`), Capa 3 (`.odkn/policy/`) y perfiles observados de deriva (`.odkn/drift/`).
* [`viz.html`](viz.html) — Visualización interactiva del grafo de conocimiento y relaciones ODKN.
* [`llms.txt`](llms.txt) — Índice ligero de descubrimiento para agentes y herramientas LLM.
* [`mcp_config.example.json`](mcp_config.example.json) — Configuración portable de servidores MCP (`odkn mcp serve` y `biblio_okf.mcp_server` vía `stdio` y Streamable HTTP).
