# Conectores Bibliográficos (`API Endpoint`)

Servicios bibliográficos y orquestador federado documentados bajo **ODKN v0.4 (OKF v0.3)** con contratos `OpenAPI 3.1.0` en `x-odkn.contracts`, descriptores de acceso Capa 2 en `.odkn/access/connectors/` (`data-service` y `api-stream`) y guardrails Capa 3 en `.odkn/policy/connectors/`:

* [OpenAlex](openalex.md) — Búsqueda abierta en más de 250 millones de obras científicas, reconstrucción de resúmenes e instituciones (`BO`).
* [arXiv](arxiv.md) — Consulta Atom XML segura de preprints en física, matemáticas, computación y ciencias cuantitativas.
* [Crossref](crossref.md) — Metadatos DOI, revistas, fechas de publicación, licencias y conteo de citas.
* [Semantic Scholar](semantic-scholar.md) — Grafo académico AI2 con resúmenes TLDR, citas y enlaces `openAccessPdf`.
* [Europe PMC](europepmc.md) — Literatura biomédica y ciencias de la vida con identificadores PMID, PMCID y DOI.
* [SciELO](scielo.md) — Producción científica latinoamericana y boliviana (SciELO Bolivia / Red SciELO).
* [ORCID](orcid.md) — Registro abierto de investigadores, afiliaciones institucionales y perfiles `ORCID iD`.
* [Búsqueda Federada](federated-search.md) — Orquestador paralelo multi-fuente con deduplicación determinista y fusión de metadatos.
