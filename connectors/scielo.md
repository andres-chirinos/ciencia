---
type: API Endpoint
title: "Conector SciELO (Ciencia Abierta Latinoamericana y Bolivia)"
description: "Servicio para consultar artículos científicos en la red SciELO y SciELO Bolivia con respaldo automático vía filtro SciELO en OpenAlex."
resource: "https://search.scielo.org/"
tags:
  - scielo
  - latam
  - bolivia
  - open-access
  - connector
  - "TLP:CLEAR"
status: stable
generated:
  by: "agent:biblio-okf/0.1"
  at: "2026-11-29T16:00:00Z"
sources:
  - id: scielo-openapi
    resource: "/connectors/scielo/openapi.yaml"
    title: "Especificación OpenAPI 3.1.0 de SciELO"
  - id: scielo-search
    resource: "https://search.scielo.org/"
    title: "Portal de búsqueda SciELO"
  - id: scielo-articlemeta
    resource: "https://articlemeta.scielo.org/api/v1/"
    title: "API ArticleMeta de SciELO"
x-odkn:
  labels:
    pref_label:
      es: "Conector SciELO"
      en: "SciELO Connector"
    alt_label:
      es:
        - "SciELO Bolivia"
        - "Red SciELO"
      en:
        - "SciELO Network API"
  contracts:
    - standard: "openapi/3.1.0"
      path: "/connectors/scielo/openapi.yaml"
      sha256: "a97af8540bc5f077c888c916e7a94e8678d48423d68b869dcde267af48362203"
      format: "yaml"
  relations:
    - predicate: "dct:spatial"
      path: "/concepts/bolivia.md"
    - predicate: "skos:related"
      path: "/concepts/scientific-publication.md"
    - predicate: "skos:related"
      path: "/concepts/open-access.md"
    - predicate: "skos:exactMatch"
      ref: "wd:Q7433757"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q591041"
---

# Conector SciELO

Integra la red regional [SciELO](https://search.scielo.org/)[^scielo-search] y la API [ArticleMeta](https://articlemeta.scielo.org/api/v1/)[^scielo-articlemeta] (incluyendo SciELO Bolivia `bol`) bajo el contrato [openapi.yaml](scielo/openapi.yaml)[^scielo-openapi], vinculando [Publicación Científica](../concepts/scientific-publication.md), [Acceso Abierto](../concepts/open-access.md) y [Bolivia](../concepts/bolivia.md).

## Acceso y Ejecución

- **Descriptor ODKN Capa 2:** `.odkn/access/connectors/scielo.access.json` (`data-service`, conector `biblio-scielo`, solo lectura).
- **Política ODKN Capa 3:** `.odkn/policy/connectors/scielo.policy.json` (`L0`, `TLP:CLEAR`).
- **CLI Python local:**

```bash
python3 scripts/run_scielo.py --query "salud publica" --country "BO" --limit 5 --offline
```

[^scielo-openapi]: Especificación OpenAPI 3.1.0 (`connectors/scielo/openapi.yaml`).
[^scielo-search]: Portal de búsqueda SciELO (`https://search.scielo.org/`).
[^scielo-articlemeta]: API ArticleMeta de SciELO (`https://articlemeta.scielo.org/api/v1/`).
