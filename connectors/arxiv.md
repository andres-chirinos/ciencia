---
type: API Endpoint
title: "Conector arXiv (Preprints Atom XML)"
description: "Servicio con parser XML protegido contra XXE para buscar preprints científicos en arXiv.org (PDF, categorías y DOIs asociados)."
resource: "https://export.arxiv.org/api/query"
tags:
  - arxiv
  - preprints
  - open-access
  - connector
  - "TLP:CLEAR"
status: stable
generated:
  by: "agent:biblio-okf/0.1"
  at: "2026-11-29T16:00:00Z"
sources:
  - id: arxiv-openapi
    resource: "/connectors/arxiv/openapi.yaml"
    title: "Especificación OpenAPI 3.1.0 de arXiv"
  - id: arxiv-api
    resource: "https://export.arxiv.org/api/query"
    title: "Endpoint público arXiv Atom Query API"
x-odkn:
  labels:
    pref_label:
      es: "Conector arXiv"
      en: "arXiv Connector"
    alt_label:
      es:
        - "API de preprints arXiv"
      en:
        - "arXiv Query API"
  contracts:
    - standard: "openapi/3.1.0"
      path: "/connectors/arxiv/openapi.yaml"
      sha256: "eb90373d5a5a5a1610b3ee9565b4e25ae02ee52a0940257be34246b561c9a382"
      format: "yaml"
  relations:
    - predicate: "skos:related"
      path: "/concepts/scientific-publication.md"
    - predicate: "skos:related"
      path: "/concepts/open-access.md"
    - predicate: "skos:exactMatch"
      ref: "wd:Q118398"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q591041"
---

# Conector arXiv

Consulta el feed Atom XML de [arXiv](https://export.arxiv.org/api/query)[^arxiv-api] con protección XXE (`parse_xml_safe`) siguiendo el contrato [openapi.yaml](arxiv/openapi.yaml)[^arxiv-openapi], mapeando preprints hacia [Publicación Científica](../concepts/scientific-publication.md) y [Acceso Abierto](../concepts/open-access.md).

## Acceso y Ejecución

- **Descriptor ODKN Capa 2:** `.odkn/access/connectors/arxiv.access.json` (`data-service`, conector `biblio-arxiv`, solo lectura).
- **Política ODKN Capa 3:** `.odkn/policy/connectors/arxiv.policy.json` (`L0`, `TLP:CLEAR`).
- **CLI Python local:**

```bash
python3 scripts/run_arxiv.py --query "cosmic rays chacaltaya" --limit 5 --offline
```

[^arxiv-openapi]: Especificación OpenAPI 3.1.0 (`connectors/arxiv/openapi.yaml`).
[^arxiv-api]: Endpoint público Atom XML de arXiv (`https://export.arxiv.org/api/query`).
