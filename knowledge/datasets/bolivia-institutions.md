---
type: Dataset
title: Directorio y desempeño de instituciones científicas de Bolivia
description: Indicadores bibliométricos observados de 47 universidades, centros y entidades bolivianas
  verificadas con cobertura integral 9/9 departamentos INE-DPA, ROR, 24,132 perfiles ORCID y tasas reales
  de acceso abierto y colaboración.
resource: /datasets/bolivia-institutions/bolivia_institutions.csv
tags:
- bolivia
- institutions
- universities
- ror
- orcid
- TLP:CLEAR
status: stable
generated:
  by: process:bolivia-science-harvester
  at: '2026-12-25T01:37:20Z'
sources:
- id: dp-bolivia-institutions
  resource: /datasets/bolivia-institutions/datapackage.yaml
  title: Data Package Frictionless de Directorio y desempeño de instituciones científicas de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Instituciones científicas de Bolivia
      en: Bolivia research institutions
  coverage:
    temporal:
      start: '2010-01-01'
      end: '2026-12-25'
      accrual_periodicity: P1W
    spatial_bbox:
    - -69.64
    - -22.9
    - -57.45
    - -9.67
  metadata:
  - standard: datapackage/2.0
    path: /datasets/bolivia-institutions/datapackage.yaml
    sha256: 4894462ff6d1b3b36d2dec4020feb127738357148537055d5219f32a4e50db8e
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /datasets/bolivia-institutions/datapackage.yaml
    sha256: 4894462ff6d1b3b36d2dec4020feb127738357148537055d5219f32a4e50db8e
    format: yaml
  distributions:
  - path: /datasets/bolivia-institutions/bolivia_institutions.csv
    sha256: a50429c8cd8332dc33a2ab0b6c1472e558d9cca5efd365859ee8a68a56cd86ef
    media_type: text/csv
    format: csv
    byte_size: 9685
  - path: /datasets/bolivia-institutions/bolivia_institutions.parquet
    sha256: 24bf68f70fcf631335a0c6f428c4fa7d31c5945a9695a19ff712318fcd4c4e50
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 19467
  lineage:
  - relation: prov:wasGeneratedBy
    ref: https://github.com/andres-chirinos/ciencia/blob/main/scripts/build_processed_data.py
    engine: python
    job: build_processed_data
  - relation: prov:wasDerivedFrom
    path: /services/openalex.md
  - relation: prov:wasDerivedFrom
    path: /services/orcid.md
  - relation: prov:wasDerivedFrom
    path: /services/scielo.md
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
  - predicate: dcat:theme
    path: /concepts/research-institution.md
  - predicate: skos:related
    path: /crosswalks/ciencia-departamentos-a-ine-dpa.md
  - predicate: skos:related
    path: /crosswalks/ciencia-instituciones-a-ror.md
  - predicate: skos:related
    path: /rules/cuarentena-homonimos-institucionales.md
  - predicate: skos:relatedMatch
    ref: wd:Q31855
---

# Directorio y desempeño de instituciones científicas de Bolivia

Cubre **47 instituciones bolivianas verificadas** con presencia en los **9/9 departamentos INE-DPA (`01`–`09`)**, incluyendo Tarija (`06`) y Pando (`09`), respaldadas por su contrato Frictionless[^dp-bolivia-institutions]. La exclusión auditable de 8 homónimos institucionales consta en [bolivia-institution-audit](./bolivia-institution-audit.md) y [cuarentena-homonimos-institucionales](../rules/cuarentena-homonimos-institucionales.md).

- Variables asociadas: [`codigo_ine_dep`](../variables/codigo-ine-dep.md), [`department`](../variables/department.md), [`ror_id`](../variables/ror-id.md), [`institution_type`](../variables/institution-type.md), [`h_index_est`](../variables/h-index-est.md)
