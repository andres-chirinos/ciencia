---
type: API Endpoint
title: "Conector ORCID (Investigadores y Afiliaciones)"
description: "Servicio para consultar perfiles de personas investigadoras, identificadores ORCID iD y afiliaciones institucionales (ej. country:BO)."
resource: "https://pub.orcid.org/v3.0/expanded-search/"
tags:
  - orcid
  - researchers
  - affiliations
  - connector
  - "TLP:CLEAR"
status: stable
generated:
  by: "agent:biblio-okf/0.1"
  at: "2026-11-29T16:00:00Z"
sources:
  - id: orcid-openapi
    resource: "/connectors/orcid/openapi.yaml"
    title: "Especificación OpenAPI 3.1.0 de ORCID"
  - id: orcid-api
    resource: "https://pub.orcid.org/v3.0/expanded-search/"
    title: "Endpoint público ORCID v3.0 Expanded Search API"
x-odkn:
  labels:
    pref_label:
      es: "Conector ORCID"
      en: "ORCID Connector"
    alt_label:
      es:
        - "API pública ORCID v3.0"
      en:
        - "ORCID Public API"
  contracts:
    - standard: "openapi/3.1.0"
      path: "/connectors/orcid/openapi.yaml"
      sha256: "4734fd7ba0d098f49d2d3e9de8a0f83a1265518706d441a702a1ef7eba6c4f74"
      format: "yaml"
  relations:
    - predicate: "skos:related"
      path: "/concepts/research-institution.md"
    - predicate: "dct:spatial"
      path: "/concepts/bolivia.md"
    - predicate: "skos:exactMatch"
      ref: "wd:Q51044"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q31855"
---

# Conector ORCID

Consulta la API pública [ORCID v3.0](https://pub.orcid.org/v3.0/expanded-search/)[^orcid-api] conforme al contrato [openapi.yaml](orcid/openapi.yaml)[^orcid-openapi], devolviendo perfiles `Researcher` vinculados con [Institución de Investigación](../concepts/research-institution.md) y [Bolivia](../concepts/bolivia.md).

## Acceso y Ejecución

- **Descriptor ODKN Capa 2:** `.odkn/access/connectors/orcid.access.json` (`data-service`, conector `biblio-orcid`, solo lectura).
- **Política ODKN Capa 3:** `.odkn/policy/connectors/orcid.policy.json` (`L0`, `TLP:CLEAR`).
- **CLI Python local:**

```bash
python3 scripts/run_orcid.py --query "UMSA" --country "BO" --limit 5 --offline
```

[^orcid-openapi]: Especificación OpenAPI 3.1.0 (`connectors/orcid/openapi.yaml`).
[^orcid-api]: Endpoint público ORCID v3.0 Expanded Search API (`https://pub.orcid.org/v3.0/expanded-search/`).
