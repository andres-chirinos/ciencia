---
type: API Endpoint
title: "Conector OpenAlex (Obras Científicas y Afiliaciones)"
description: "Servicio de consulta abierta de publicaciones académicas, reconstrucción de resúmenes desde abstract_inverted_index y filtrado por país (BO) y acceso abierto en OpenAlex."
resource: "https://api.openalex.org/works"
tags:
  - openalex
  - bibliometrics
  - open-science
  - connector
  - "TLP:CLEAR"
status: stable
generated:
  by: "agent:biblio-okf/0.1"
  at: "2026-11-29T16:00:00Z"
sources:
  - id: openalex-openapi
    resource: "/connectors/openalex/openapi.yaml"
    title: "Especificación OpenAPI 3.1.0 de OpenAlex"
  - id: openalex-api
    resource: "https://api.openalex.org/works"
    title: "Endpoint público OpenAlex Works API"
x-odkn:
  labels:
    pref_label:
      es: "Conector OpenAlex"
      en: "OpenAlex Connector"
    alt_label:
      es:
        - "API de OpenAlex"
      en:
        - "OpenAlex Works API"
  contracts:
    - standard: "openapi/3.1.0"
      path: "/connectors/openalex/openapi.yaml"
      sha256: "7508ef356d5f7e34cd2884caa2293ee1eee157eb4687e5866e111997dedae901"
      format: "yaml"
  relations:
    - predicate: "skos:related"
      path: "/concepts/scientific-publication.md"
    - predicate: "skos:related"
      path: "/concepts/open-access.md"
    - predicate: "skos:exactMatch"
      ref: "wd:Q107507571"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q591041"
---

# Conector OpenAlex

Consulta el catálogo abierto [OpenAlex](https://api.openalex.org/works)[^openalex-api] bajo el contrato técnico [openapi.yaml](openalex/openapi.yaml)[^openalex-openapi], normalizando cada registro hacia [Publicación Científica](../concepts/scientific-publication.md) en formatos JSON, ODKN Markdown o BibTeX.

## Acceso y Ejecución

- **Descriptor ODKN Capa 2:** `.odkn/access/connectors/openalex.access.json` (`data-service`, conector `biblio-openalex`, solo lectura).
- **Política ODKN Capa 3:** `.odkn/policy/connectors/openalex.policy.json` (`L0`, `TLP:CLEAR`).
- **CLI Python local:**

```bash
python3 scripts/run_openalex.py --query "litio bolivia" --limit 5 --offline
```

[^openalex-openapi]: Especificación OpenAPI 3.1.0 (`connectors/openalex/openapi.yaml`).
[^openalex-api]: Endpoint público OpenAlex Works API (`https://api.openalex.org/works`).
