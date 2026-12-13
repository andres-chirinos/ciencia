---
type: API Endpoint
title: "Conector Europe PMC (Biomedicina y Ciencias de la Vida)"
description: "Servicio para consultar literatura biomédica en Europe PMC (PMID, PMCID, DOI, revistas y estado de acceso abierto)."
resource: "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
tags:
  - europepmc
  - biomedicine
  - pubmed
  - connector
  - "TLP:CLEAR"
status: stable
generated:
  by: "agent:biblio-okf/0.1"
  at: "2026-11-29T16:00:00Z"
sources:
  - id: europepmc-openapi
    resource: "/connectors/europepmc/openapi.yaml"
    title: "Especificación OpenAPI 3.1.0 de Europe PMC"
  - id: europepmc-api
    resource: "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
    title: "Endpoint público Europe PMC REST Search API"
x-odkn:
  labels:
    pref_label:
      es: "Conector Europe PMC"
      en: "Europe PMC Connector"
    alt_label:
      es:
        - "API REST de Europe PMC"
      en:
        - "Europe PMC REST API"
  contracts:
    - standard: "openapi/3.1.0"
      path: "/connectors/europepmc/openapi.yaml"
      sha256: "af971ba10d93457b6ab0b19cf0ed2179f68b4ee1dc8fcc8f2432cf3f99300fd9"
      format: "yaml"
  relations:
    - predicate: "skos:related"
      path: "/concepts/scientific-publication.md"
    - predicate: "skos:related"
      path: "/concepts/open-access.md"
    - predicate: "skos:exactMatch"
      ref: "wd:Q5412157"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q591041"
---

# Conector Europe PMC

Consulta la API REST de [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/search)[^europepmc-api] conforme al contrato [openapi.yaml](europepmc/openapi.yaml)[^europepmc-openapi] para literatura biomédica, dengue, Chagas, altura y salud pública hacia [Publicación Científica](../concepts/scientific-publication.md).

## Acceso y Ejecución

- **Descriptor ODKN Capa 2:** `.odkn/access/connectors/europepmc.access.json` (`data-service`, conector `biblio-europepmc`, solo lectura).
- **Política ODKN Capa 3:** `.odkn/policy/connectors/europepmc.policy.json` (`L0`, `TLP:CLEAR`).
- **CLI Python local:**

```bash
python3 scripts/run_europepmc.py --query "chagas bolivia" --limit 5 --offline
```

[^europepmc-openapi]: Especificación OpenAPI 3.1.0 (`connectors/europepmc/openapi.yaml`).
[^europepmc-api]: Endpoint público Europe PMC REST API (`https://www.ebi.ac.uk/europepmc/webservices/rest/search`).
