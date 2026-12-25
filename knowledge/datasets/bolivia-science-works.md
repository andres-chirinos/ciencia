---
type: Dataset
title: Corpus de publicaciones científicas de Bolivia (1996–2026)
description: Registro bibliográfico enriquecido (38 columnas) de 505 publicaciones científicas bolivianas
  verificadas con 67.33% de corroboración multifuente (340/505), 341 obras con atribución departamental
  9/9 y 164 en cobertura nacional explícita 1:0.
resource: /datasets/bolivia-science-works/bolivia_works.csv
tags:
- bolivia
- publications
- open-access
- bibliography
- multisource
- TLP:CLEAR
status: stable
generated:
  by: process:bolivia-science-harvester
  at: '2026-12-25T01:37:20Z'
sources:
- id: dp-bolivia-science-works
  resource: /datasets/bolivia-science-works/datapackage.yaml
  title: Data Package Frictionless de Corpus de publicaciones científicas de Bolivia (1996–2026)
x-odkn:
  labels:
    pref_label:
      es: Publicaciones científicas de Bolivia
      en: Bolivia scholarly publications corpus
  coverage:
    temporal:
      start: '1996-01-01'
      end: '2026-12-23'
      accrual_periodicity: P1W
    spatial_bbox:
    - -69.64
    - -22.9
    - -57.45
    - -9.67
  metadata:
  - standard: datapackage/2.0
    path: /datasets/bolivia-science-works/datapackage.yaml
    sha256: e124bf1fbd5de6bd7f1eed08344e6f326800e5ae07d10adb547dd37c8a266e76
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /datasets/bolivia-science-works/datapackage.yaml
    sha256: e124bf1fbd5de6bd7f1eed08344e6f326800e5ae07d10adb547dd37c8a266e76
    format: yaml
  distributions:
  - path: /datasets/bolivia-science-works/bolivia_works.csv
    sha256: df051e1c8a63d3ed8bcf284533e46f7579b00dc950627427701ef95877bba595
    media_type: text/csv
    format: csv
    byte_size: 725498
  - path: /datasets/bolivia-science-works/bolivia_works.parquet
    sha256: 3cb5b74879096c05d11d42003f8af7f37fd4d27fb27715c87f0efcb333ec0d36
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 384121
  lineage:
  - relation: prov:wasGeneratedBy
    ref: https://github.com/andres-chirinos/ciencia/blob/main/scripts/enrich_multisource_bolivia.py
    engine: python
    job: enrich_multisource_bolivia
  - relation: prov:wasDerivedFrom
    path: /services/openalex.md
  - relation: prov:wasDerivedFrom
    path: /services/crossref.md
  - relation: prov:wasDerivedFrom
    path: /services/europepmc.md
  - relation: prov:wasDerivedFrom
    path: /services/scielo.md
  - relation: prov:wasDerivedFrom
    path: /services/arxiv.md
  - relation: prov:wasDerivedFrom
    path: /services/semantic-scholar.md
  - relation: prov:wasDerivedFrom
    path: /services/orcid.md
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
  - predicate: dcat:theme
    path: /concepts/scientific-publication.md
  - predicate: dcat:theme
    path: /concepts/open-access.md
  - predicate: skos:related
    path: /rules/cobertura-territorial-nacional.md
  - predicate: skos:related
    path: /rules/cuarentena-homonimos-institucionales.md
  - predicate: skos:related
    path: /rules/corroboracion-multifuente.md
  - predicate: skos:related
    path: /rules/deduplicacion-federada.md
  - predicate: skos:relatedMatch
    ref: wd:Q591041
---

# Corpus de publicaciones científicas de Bolivia (1996–2026)

Base curada de 505 publicaciones verificadas (38 columnas) documentada mediante contrato Frictionless[^dp-bolivia-science-works], integrando OpenAlex, Crossref, Europe PMC, SciELO Bolivia (86 artículos diamante), arXiv (51 preimpresiones limpias), Semantic Scholar y ORCID (**340/505 = 67.33%** corroboradas en múltiples fuentes).

- **Cobertura territorial**: 341 publicaciones atribuidas a los 9 departamentos INE-DPA (`01`–`09`) y 164 registros con etiqueta nacional `"Bolivia"` tratados explícitamente como `1:0` según [cobertura-territorial-nacional](../rules/cobertura-territorial-nacional.md).
- **Cuarentena auditable**: 16 obras homónimas institucionales y 8 falsos positivos de arXiv aislados conforme a [cuarentena-homonimos-institucionales](../rules/cuarentena-homonimos-institucionales.md).
- **Variables asociadas**: [`oa_status`](../variables/oa-status.md), [`work_type`](../variables/work-type.md), [`cited_by_count`](../variables/cited-by-count.md), [`corroboration_count`](../variables/corroboration-count.md), [`codigo_ine_dep`](../variables/codigo-ine-dep.md), [`scientific_field`](../variables/scientific-field.md).
