---
type: API Endpoint
title: "Conector Semantic Scholar (Grafo Académico y TLDR)"
description: "Servicio sobre el grafo académico Semantic Scholar para búsqueda de artículos, resúmenes TLDR, PDFs de acceso abierto y citas."
resource: "https://api.semanticscholar.org/graph/v1/paper/search"
tags:
  - semantic-scholar
  - citations
  - tldr
  - connector
  - "TLP:CLEAR"
status: stable
generated:
  by: "agent:biblio-okf/0.1"
  at: "2026-11-29T16:00:00Z"
sources:
  - id: s2-openapi
    resource: "/connectors/semantic-scholar/openapi.yaml"
    title: "Especificación OpenAPI 3.1.0 de Semantic Scholar"
  - id: s2-api
    resource: "https://api.semanticscholar.org/graph/v1/paper/search"
    title: "Endpoint público Semantic Scholar Academic Graph API"
x-odkn:
  labels:
    pref_label:
      es: "Conector Semantic Scholar"
      en: "Semantic Scholar Connector"
    alt_label:
      es:
        - "API Academic Graph Semantic Scholar"
      en:
        - "Semantic Scholar Graph API"
  contracts:
    - standard: "openapi/3.1.0"
      path: "/connectors/semantic-scholar/openapi.yaml"
      sha256: "cc4b5337bda714335253bfcc9a1d2400a558f9e326c80472635bc67ee0eb7612"
      format: "yaml"
  relations:
    - predicate: "skos:related"
      path: "/concepts/scientific-publication.md"
    - predicate: "skos:exactMatch"
      ref: "wd:Q22908627"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q591041"
---

# Conector Semantic Scholar

Consulta el grafo académico de [Semantic Scholar](https://api.semanticscholar.org/graph/v1/paper/search)[^s2-api] según el contrato [openapi.yaml](semantic-scholar/openapi.yaml)[^s2-openapi], mapeando cada artículo hacia [Publicación Científica](../concepts/scientific-publication.md).

## Acceso y Ejecución

- **Descriptor ODKN Capa 2:** `.odkn/access/connectors/semantic-scholar.access.json` (`data-service`, conector `biblio-semantic-scholar`, solo lectura).
- **Política ODKN Capa 3:** `.odkn/policy/connectors/semantic-scholar.policy.json` (`L0`, `TLP:CLEAR`).
- **CLI Python local:**

```bash
python3 scripts/run_semantic_scholar.py --query "lithium salar uyuni" --limit 5 --offline
```

[^s2-openapi]: Especificación OpenAPI 3.1.0 (`connectors/semantic-scholar/openapi.yaml`).
[^s2-api]: Endpoint público Semantic Scholar Graph API (`https://api.semanticscholar.org/graph/v1/paper/search`).
