---
type: API Endpoint
title: "Conector Crossref (DOIs y Metadatos Editoriales)"
description: "Servicio para consultar obras y resolver DOIs en Crossref REST API con extracción de licencias, revistas y conteo de referencias."
resource: "https://api.crossref.org/works"
tags:
  - crossref
  - doi
  - metadata
  - connector
  - "TLP:CLEAR"
status: stable
generated:
  by: "agent:biblio-okf/0.1"
  at: "2026-11-29T16:00:00Z"
sources:
  - id: crossref-openapi
    resource: "/connectors/crossref/openapi.yaml"
    title: "Especificación OpenAPI 3.1.0 de Crossref"
  - id: crossref-api
    resource: "https://api.crossref.org/works"
    title: "Endpoint público Crossref REST Works API"
x-odkn:
  labels:
    pref_label:
      es: "Conector Crossref"
      en: "Crossref Connector"
    alt_label:
      es:
        - "API de metadatos DOI Crossref"
      en:
        - "Crossref REST API"
  contracts:
    - standard: "openapi/3.1.0"
      path: "/connectors/crossref/openapi.yaml"
      sha256: "7b680fcd3e654e1fec2cc5e3fd3c910226b1c72abe70be8c78387aacac3aca5b"
      format: "yaml"
  relations:
    - predicate: "skos:related"
      path: "/concepts/scientific-publication.md"
    - predicate: "skos:exactMatch"
      ref: "wd:Q5188229"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q591041"
---

# Conector Crossref

Consulta metadatos oficiales de registro DOI en [Crossref](https://api.crossref.org/works)[^crossref-api] conforme al contrato [openapi.yaml](crossref/openapi.yaml)[^crossref-openapi], normalizando hacia el modelo [Publicación Científica](../concepts/scientific-publication.md).

## Acceso y Ejecución

- **Descriptor ODKN Capa 2:** `.odkn/access/connectors/crossref.access.json` (`data-service`, conector `biblio-crossref`, solo lectura).
- **Política ODKN Capa 3:** `.odkn/policy/connectors/crossref.policy.json` (`L0`, `TLP:CLEAR`).
- **CLI Python local:**

```bash
python3 scripts/run_crossref.py --query "andes climate bolivia" --limit 5 --offline
```

[^crossref-openapi]: Especificación OpenAPI 3.1.0 (`connectors/crossref/openapi.yaml`).
[^crossref-api]: Endpoint público Crossref Works API (`https://api.crossref.org/works`).
