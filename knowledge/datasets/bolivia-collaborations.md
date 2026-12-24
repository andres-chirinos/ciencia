---
type: Dataset
title: Red de colaboración científica internacional de Bolivia
description: Principales 20 países socios en coautorías científicas con instituciones bolivianas, desagregados
  por región, volumen compartido, acceso abierto, citas y disciplina principal.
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
  at: '2026-11-29T17:28:29Z'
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
      end: '2026-12-01'
      accrual_periodicity: P1W
    spatial_bbox:
    - -69.64
    - -22.9
    - -57.45
    - -9.67
  metadata:
  - standard: datapackage/2.0
    path: /datasets/bolivia-collaborations/datapackage.yaml
    sha256: 151c46287aa9cdae24f7fe127eeaaa363a554a92a8f882df87e45d9e8a2b88c2
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /datasets/bolivia-collaborations/datapackage.yaml
    sha256: 151c46287aa9cdae24f7fe127eeaaa363a554a92a8f882df87e45d9e8a2b88c2
    format: yaml
  distributions:
  - path: /datasets/bolivia-collaborations/bolivia_collaborations.csv
    sha256: 803c61fa2a89d6971f3e468244afa3dbd17aea8def9cf5cc08ca13f065420c7e
    media_type: text/csv
    format: csv
    byte_size: 1904
  - path: /datasets/bolivia-collaborations/bolivia_collaborations.parquet
    sha256: f594601a67980b642eeab534ea5e8b67cfcc0a3f66854822132a5811dd5545b5
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 7989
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
  - predicate: skos:relatedMatch
    ref: wd:Q750
---

# Red de colaboración científica internacional de Bolivia

Resume los 20 países con mayor número de publicaciones conjuntas con afiliaciones bolivianas, descrito por su contrato Frictionless[^dp-bolivia-collaborations]. Alimenta el cómputo atestiguado de [colaboración internacional](../computations/international-collab-bo.md).
