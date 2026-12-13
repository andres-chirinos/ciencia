# Registro de Procedencia — Ciencia Abierta Bolivia

## 2026-12-13

- **Migración a ODKN v0.4 / OKF v0.3**: eliminación de la configuración legada `okf.yaml` (OKF v0.4.1) y adopción del manifiesto raíz en `index.md` (`okf_version: "0.3"` + sobre `x-odkn` con `base_uri`, `tlp_ceiling: TLP:CLEAR`, prefijos CURIE y `trust_policy: gradual`).
- **Espacio de datos en tres capas (`.odkn/`)**: incorporación de descriptores ejecutables Capa 2 en `.odkn/access/` (`tabular-descriptor`, `data-service`, `api-stream`), guardrails de gobernanza Capa 3 en `.odkn/policy/` (`authoritative: false`, nivel `L0`), perfiles observados de deriva en `.odkn/drift/` y manifiesto de descubrimiento `.odkn/manifest.json` (con alias HTTP `/.well-known/odkn.json`).
- **Normalización de conocimiento, contratos y atestación**: creación de `.gitattributes` con fines de línea LF para integridad de hashes y firmas DSSE, adición del quinto dataset `datasets/bolivia-annual.md` (`datapackage.yaml`), incorporación del atestador SQL determinístico `attesters/sql_equality.py`, migración de entidades a tipos canónicos (`Concept`, `Dataset`, `API Endpoint`, `Attested Computation`, `Metric`) y puerta de validación `odkn validate . --strict --check-crosswalk --json` en CI.

## 2026-11-29

- **Bundle initialized (OKF v0.4.1)** by `agent:biblio-okf/0.1`: estructura raíz (`okf.yaml`, `index.md`, `llms.txt`, `mcp_config.example.json`), ontología semántica (`concepts/*.md` con anclas Wikidata `Q750`, `Q591041`, `Q232932`, `Q31855`), 8 conectores ejecutables `dcat:DataService` (`connectors/*.md` + `openapi.yaml` + `owl-cli.yaml`), 3 cómputos atestados DuckDB (`computations/*.md`) y métrica KPI (`metrics/bolivia-science-kpis.md`).
- **MCP Servers configured**: servidor nativo Python JSON-RPC 2.0 (`biblio_okf.mcp_server`, protocolo `2025-03-26`, transportes `stdio` y Streamable HTTP `/mcp`) y proyección dinámica de contratos vía `okf serve -bundle .`.
