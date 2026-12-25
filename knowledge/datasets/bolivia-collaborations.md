---
type: Dataset
title: Red de colaboración científica internacional de Bolivia
description: Principales 25 países socios limpios en coautorías científicas con instituciones bolivianas,
  desagregados por código macro-regional, volumen compartido, acceso abierto, citas reales y disciplina
  principal.
resource: /datasets/bolivia-collaborations/bolivia_collaborations.csv
tags:
- bolivia
- collaboration
- international
- coauthorship
- TLP:CLEAR
status: stable
generated:
  by: process:bolivia-science-harvester
  at: '2026-12-25T01:37:20Z'
sources:
- id: dp-bolivia-collaborations
  resource: /datasets/bolivia-collaborations/datapackage.yaml
  title: Data Package Frictionless de Red de colaboración científica internacional de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Colaboración internacional de Bolivia
      en: Bolivia international scientific collaborations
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
    path: /datasets/bolivia-collaborations/datapackage.yaml
    sha256: 64297e70e7328ca73c1d36ef3f1b7765430579c00d75a360566c7ad54a9d2c15
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /datasets/bolivia-collaborations/datapackage.yaml
    sha256: 64297e70e7328ca73c1d36ef3f1b7765430579c00d75a360566c7ad54a9d2c15
    format: yaml
  distributions:
  - path: /datasets/bolivia-collaborations/bolivia_collaborations.csv
    sha256: a0cb551bd87b2a18eef62fa0af3a81d763ca6621f9a5a425975ceb03e9ff95f9
    media_type: text/csv
    format: csv
    byte_size: 2344
  - path: /datasets/bolivia-collaborations/bolivia_collaborations.parquet
    sha256: c9c682985b14bae9a8a5ed517687ea06d3f48e6a6521eca42e530f04d86cbb4d
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 8728
  lineage:
  - relation: prov:wasGeneratedBy
    ref: https://github.com/andres-chirinos/ciencia/blob/main/scripts/build_processed_data.py
    engine: python
    job: build_processed_data
  - relation: prov:wasDerivedFrom
    path: /services/openalex.md
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
  - predicate: dcat:theme
    path: /concepts/scientific-publication.md
  - predicate: skos:related
    path: /classifications/partner-regions.md
  - predicate: skos:relatedMatch
    ref: wd:Q750
---

# Red de colaboración científica internacional de Bolivia

Resume los **25 países socios** con mayor número de publicaciones conjuntas libres de contaminación homónima con afiliaciones bolivianas, armonizados por `region_code` frente a [partner-regions](../classifications/partner-regions.md) y descritos por su contrato Frictionless[^dp-bolivia-collaborations]. Alimenta el cómputo atestiguado de [colaboración internacional](../computations/international-collab-bo.md).
