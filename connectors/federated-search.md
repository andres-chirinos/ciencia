---
type: API Endpoint
title: "Conector de Búsqueda Bibliográfica Federada (7 Fuentes)"
description: "Orquestador paralelo multi-fuente que consulta simultáneamente OpenAlex, arXiv, Crossref, Semantic Scholar, Europe PMC, SciELO y ORCID con deduplicación determinista y fusión de metadatos."
resource: "/scripts/run_federated.py"
tags:
  - federated-search
  - deduplication
  - open-science
  - connector
  - "TLP:CLEAR"
status: stable
generated:
  by: "agent:biblio-okf/0.1"
  at: "2026-11-29T16:00:00Z"
sources:
  - id: federated-openapi
    resource: "/connectors/federated-search/openapi.yaml"
    title: "Especificación OpenAPI 3.1.0 de Búsqueda Federada"
  - id: src-openalex
    resource: "/connectors/openalex.md"
    title: "Conector OpenAlex"
  - id: src-arxiv
    resource: "/connectors/arxiv.md"
    title: "Conector arXiv"
  - id: src-crossref
    resource: "/connectors/crossref.md"
    title: "Conector Crossref"
  - id: src-s2
    resource: "/connectors/semantic-scholar.md"
    title: "Conector Semantic Scholar"
  - id: src-europepmc
    resource: "/connectors/europepmc.md"
    title: "Conector Europe PMC"
  - id: src-scielo
    resource: "/connectors/scielo.md"
    title: "Conector SciELO"
  - id: src-orcid
    resource: "/connectors/orcid.md"
    title: "Conector ORCID"
x-odkn:
  labels:
    pref_label:
      es: "Búsqueda Bibliográfica Federada"
      en: "Federated Bibliographic Search"
    alt_label:
      es:
        - "Orquestador multi-fuente de ciencia abierta"
      en:
        - "Multi-source Scholarly Search Orchestrator"
  contracts:
    - standard: "openapi/3.1.0"
      path: "/connectors/federated-search/openapi.yaml"
      sha256: "ff4a9702db006fed8e47bc6c1e788aa086f457c7e42be3c99a0e545c14810b6e"
      format: "yaml"
  relations:
    - predicate: "skos:related"
      path: "/concepts/scientific-publication.md"
    - predicate: "skos:related"
      path: "/concepts/open-access.md"
    - predicate: "dct:spatial"
      path: "/concepts/bolivia.md"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q591041"
    - predicate: "skos:relatedMatch"
      ref: "wd:Q232932"
---

# Conector de Búsqueda Federada

Ejecuta consultas paralelas bajo el contrato [openapi.yaml](federated-search/openapi.yaml)[^federated-openapi] sobre los siete conectores bibliográficos individuales:

* [OpenAlex](openalex.md)[^src-openalex]
* [arXiv](arxiv.md)[^src-arxiv]
* [Crossref](crossref.md)[^src-crossref]
* [Semantic Scholar](semantic-scholar.md)[^src-s2]
* [Europe PMC](europepmc.md)[^src-europepmc]
* [SciELO](scielo.md)[^src-scielo]
* [ORCID](orcid.md)[^src-orcid]

Consolida los resultados deduplicando por DOI, arXiv ID y título normalizado más año hacia [Publicación Científica](../concepts/scientific-publication.md) y [Acceso Abierto](../concepts/open-access.md).

## Acceso y Ejecución

- **Descriptor ODKN Capa 2:** `.odkn/access/connectors/federated-search.access.json` (`api-stream`, protocolo `openapi-3.1`, conector `biblio-federated`, solo lectura).
- **Política ODKN Capa 3:** `.odkn/policy/connectors/federated-search.policy.json` (`L0`, `TLP:CLEAR`).
- **CLI Python local:**

```bash
python3 scripts/run_federated.py --query "biodiversidad bolivia" --sources "openalex,scielo,europepmc" --offline
```

[^federated-openapi]: Especificación OpenAPI 3.1.0 (`connectors/federated-search/openapi.yaml`).
[^src-openalex]: Conector OpenAlex (`connectors/openalex.md`).
[^src-arxiv]: Conector arXiv (`connectors/arxiv.md`).
[^src-crossref]: Conector Crossref (`connectors/crossref.md`).
[^src-s2]: Conector Semantic Scholar (`connectors/semantic-scholar.md`).
[^src-europepmc]: Conector Europe PMC (`connectors/europepmc.md`).
[^src-scielo]: Conector SciELO (`connectors/scielo.md`).
[^src-orcid]: Conector ORCID (`connectors/orcid.md`).
