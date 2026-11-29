---
type: Log
title: Observatorio de Ciencia Abierta Bolivia — Ledger de Procedencia
---

# Bundle History (§9 Append-Only Ledger)

## 2026-11-29

- **Bundle initialized (OKF v0.4.1)** by `agent:biblio-okf/0.1`: estructura raíz (`okf.yaml`, `index.md`, `llms.txt`, `mcp_config.example.json`), ontología semántica (`concepts/*.md` con anclas Wikidata `Q750`, `Q591041`, `Q232932`, `Q31855`), 8 conectores ejecutables `dcat:DataService` (`connectors/*.md` + `openapi.yaml` + `owl-cli.yaml`), 3 cómputos atestados DuckDB (`computations/*.md`) y métrica KPI (`metrics/bolivia-science-kpis.md`).
- **MCP Servers configured**: servidor nativo Python JSON-RPC 2.0 (`biblio_okf.mcp_server`, protocolo `2025-03-26`, transportes `stdio` y Streamable HTTP `/mcp`) y proyección dinámica de contratos vía `okf serve -bundle .`.
