---
type: Dataset
title: Corpus de publicaciones científicas de Bolivia (2000–2026)
description: Registro bibliográfico de 168 publicaciones científicas verificadas con afiliación boliviana
  armonizadas entre OpenAlex y arXiv, tras cuarentena de 12 homónimos de UNANDES.
resource: /datasets/bolivia-science-works/bolivia_works.csv
tags:
- bolivia
- publications
- open-access
- bibliography
- TLP:CLEAR
status: stable
generated:
  by: process:bolivia-science-harvester
  at: '2026-11-29T17:28:29Z'
sources:
- id: dp-bolivia-science-works
  resource: /datasets/bolivia-science-works/datapackage.yaml
  title: Data Package Frictionless de Corpus de publicaciones científicas de Bolivia (2000–2026)
x-odkn:
  labels:
    pref_label:
      es: Publicaciones científicas de Bolivia
      en: Bolivia scholarly publications corpus
  coverage:
    temporal:
      start: '2000-11-13'
      end: '2026-12-01'
      accrual_periodicity: P1W
    spatial_bbox:
    - -69.64
    - -22.9
    - -57.45
    - -9.67
  metadata:
  - standard: datapackage/2.0
    path: /datasets/bolivia-science-works/datapackage.yaml
    sha256: 3d259339323166c54924614dfd8edcfbf9fd77884685dd55cd93625212cf95fb
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /datasets/bolivia-science-works/datapackage.yaml
    sha256: 3d259339323166c54924614dfd8edcfbf9fd77884685dd55cd93625212cf95fb
    format: yaml
  distributions:
  - path: /datasets/bolivia-science-works/bolivia_works.csv
    sha256: c5ac00e4895145cefde1e816e8bc830f9d50e82159280bfbf57eba2112758e14
    media_type: text/csv
    format: csv
    byte_size: 184165
  - path: /datasets/bolivia-science-works/bolivia_works.parquet
    sha256: 7365ba5ee1964d0a41aec59fe31aca92d81fe553629bfb889b8f666cecaad4c2
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 117068
  lineage:
  - relation: prov:wasGeneratedBy
    ref: https://github.com/andres-chirinos/ciencia/blob/main/scripts/harvest_bolivia.py
    engine: python
    job: harvest_bolivia
  - relation: prov:wasDerivedFrom
    path: /services/openalex.md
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
    path: /rules/cuarentena-homonimo-unandes.md
  - predicate: skos:related
    path: /rules/deduplicacion-federada.md
  - predicate: skos:relatedMatch
    ref: wd:Q591041
---

# Corpus de publicaciones científicas de Bolivia (2000–2026)

Base curada de 168 publicaciones verificadas con afiliación boliviana documentadas mediante contrato Frictionless[^dp-bolivia-science-works] (12 registros homónimos de Universidad de los Andes Colombia/Venezuela/Chile fueron aislados conforme a la [regla de cuarentena UNANDES](../rules/cuarentena-homonimo-unandes.md)). Los valores de `department` registran el literal nacional `"Bolivia"` y se vinculan con `1:0` explícito mediante la [regla de cobertura territorial](../rules/cobertura-territorial-nacional.md).

- Variables asociadas: [`oa_status`](../variables/oa-status.md), [`work_type`](../variables/work-type.md), [`cited_by_count`](../variables/cited-by-count.md)
