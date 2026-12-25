---
type: Dataset
title: Colaboración internacional por institución científica de Bolivia
description: Matriz institución por país socio con 555 vínculos verificados, armonizada con códigos departamentales
  INE-DPA y regiones partner-regions.
resource: /datasets/bolivia-inst-collaborations/bolivia_inst_collaborations.csv
tags:
- bolivia
- institutions
- collaboration
- international
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-bolivia-inst-collaborations
  resource: /datasets/bolivia-inst-collaborations/datapackage.yaml
  title: Data Package Frictionless de Colaboración internacional por institución científica de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Colaboración internacional por institución
      en: Bolivia institution international collaborations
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
    path: /datasets/bolivia-inst-collaborations/datapackage.yaml
    sha256: 23dcf4f6003c502279ab258822392c2cc3ffba9bc6f72b15681db467a4f7bd39
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /datasets/bolivia-inst-collaborations/datapackage.yaml
    sha256: 23dcf4f6003c502279ab258822392c2cc3ffba9bc6f72b15681db467a4f7bd39
    format: yaml
  distributions:
  - path: /datasets/bolivia-inst-collaborations/bolivia_inst_collaborations.csv
    sha256: 607d8079e09181289e73b2ab19583db6fb66dce3909b11fa0b5fc9e1e5b8e876
    media_type: text/csv
    format: csv
    byte_size: 46033
  - path: /datasets/bolivia-inst-collaborations/bolivia_inst_collaborations.parquet
    sha256: 5f85ae2257899eb85b427b6ce1dceff3beb28b037297e2d8502b9cf8827a65cb
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 15943
  lineage:
  - relation: prov:wasGeneratedBy
    ref: https://github.com/andres-chirinos/ciencia/blob/main/scripts/build_processed_data.py
    engine: python
    job: build_processed_data
  - relation: prov:wasDerivedFrom
    path: /datasets/bolivia-institutions.md
  - relation: prov:wasDerivedFrom
    path: /datasets/bolivia-collaborations.md
  - relation: prov:wasDerivedFrom
    path: /services/openalex.md
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
  - predicate: dcat:theme
    path: /concepts/research-institution.md
  - predicate: skos:related
    path: /classifications/partner-regions.md
  - predicate: skos:related
    path: /classifications/bolivia-departments.md
  - predicate: skos:related
    path: /crosswalks/ciencia-departamentos-a-ine-dpa.md
---

# Colaboración internacional por institución científica de Bolivia

Tabla relacional de grano `(institution_id, country_code)` con **555 vínculos institucionales** descritos bajo contrato Frictionless[^dp-bolivia-inst-collaborations], cruzando instituciones bolivianas verificadas con países socios y regiones controladas en [partner-regions](../classifications/partner-regions.md). Alimenta [institution-profile-bo](../computations/institution-profile-bo.md).
