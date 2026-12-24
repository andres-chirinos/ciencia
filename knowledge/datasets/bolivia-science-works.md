---
type: Dataset
title: Corpus de publicaciones científicas de Bolivia (2000–2026)
description: Registro bibliográfico de 180 publicaciones científicas con afiliación boliviana armonizadas
  entre OpenAlex y arXiv, con estado de acceso abierto, disciplina y citas.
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
    sha256: 8a7987184e7083228873aebd5396c821a471f90cf19bc8a877c888d31fccef36
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /datasets/bolivia-science-works/datapackage.yaml
    sha256: 8a7987184e7083228873aebd5396c821a471f90cf19bc8a877c888d31fccef36
    format: yaml
  distributions:
  - path: /datasets/bolivia-science-works/bolivia_works.csv
    sha256: 958fdebee1dc10f5f4817917b81c952973a64f85bc1858a2ed9c2fc1b4842676
    media_type: text/csv
    format: csv
    byte_size: 196751
  - path: /datasets/bolivia-science-works/bolivia_works.parquet
    sha256: 8c321b4f85f72c9031920c8f98d747984df7842ab6d34a4ea82ed4b823f35c1a
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 123929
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
    path: /rules/deduplicacion-federada.md
  - predicate: skos:relatedMatch
    ref: wd:Q591041
---

# Corpus de publicaciones científicas de Bolivia (2000–2026)

Muestra curada de 180 publicaciones con afiliación boliviana documentadas mediante contrato Frictionless[^dp-bolivia-science-works]. Los valores de `department` registran el literal nacional `"Bolivia"` y se vinculan con `1:0` explícito mediante la [regla de cobertura territorial](../rules/cobertura-territorial-nacional.md).

- Variables asociadas: [`oa_status`](../variables/oa-status.md), [`work_type`](../variables/work-type.md), [`cited_by_count`](../variables/cited-by-count.md)
