---
type: Dataset
title: Matriz departamental de especialización disciplinaria de Bolivia
description: Cruce territorial por departamento INE-DPA (9/9 departamentos) y campo científico OpenAlex
  (118 filas) con volumen, acceso abierto, citas, instituciones activas e índice de Ventaja Comparativa
  Revelada (RCA).
resource: /datasets/bolivia-dept-disciplines/bolivia_dept_disciplines.csv
tags:
- bolivia
- departments
- disciplines
- rca
- ine-dpa
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-bolivia-dept-disciplines
  resource: /datasets/bolivia-dept-disciplines/datapackage.yaml
  title: Data Package Frictionless de Matriz departamental de especialización disciplinaria de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Especialización disciplinaria por departamento
      en: Bolivia department by discipline specialization matrix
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
    path: /datasets/bolivia-dept-disciplines/datapackage.yaml
    sha256: b30b72ef8a5e5e977cc1986ac7a6a7e71aa9a8abb3394c6413adacec0ea42949
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /datasets/bolivia-dept-disciplines/datapackage.yaml
    sha256: b30b72ef8a5e5e977cc1986ac7a6a7e71aa9a8abb3394c6413adacec0ea42949
    format: yaml
  distributions:
  - path: /datasets/bolivia-dept-disciplines/bolivia_dept_disciplines.csv
    sha256: a42b035a670c7a5c59568b13d99c4d9fba6d01fc47975d5a22428c479d0c5372
    media_type: text/csv
    format: csv
    byte_size: 8443
  - path: /datasets/bolivia-dept-disciplines/bolivia_dept_disciplines.parquet
    sha256: 1608ea2d91af2770ac4753be2ef2d15795f87d4775a98c8c18b367f36c4dcb5e
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 12022
  lineage:
  - relation: prov:wasGeneratedBy
    ref: https://github.com/andres-chirinos/ciencia/blob/main/scripts/build_processed_data.py
    engine: python
    job: build_processed_data
  - relation: prov:wasDerivedFrom
    path: /datasets/bolivia-institutions.md
  - relation: prov:wasDerivedFrom
    path: /datasets/bolivia-science-works.md
  - relation: prov:wasDerivedFrom
    path: /services/openalex.md
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
  - predicate: dcat:theme
    path: /concepts/scientific-publication.md
  - predicate: skos:related
    path: /classifications/bolivia-departments.md
  - predicate: skos:related
    path: /classifications/scientific-fields.md
  - predicate: skos:related
    path: /crosswalks/ciencia-departamentos-a-ine-dpa.md
  - predicate: skos:related
    path: /variables/rca-specialization.md
---

# Matriz departamental de especialización disciplinaria de Bolivia

Tabla relacional de grano `(codigo_ine_dep, field_id)` con **118 filas** que cubre los **9/9 departamentos INE-DPA (`01`–`09`)** y sus disciplinas científicas activas bajo contrato Frictionless[^dp-bolivia-dept-disciplines]. Permite evaluar especialización territorial relativa mediante [`rca_index`](../variables/rca-specialization.md) y respalda el cómputo [dept-discipline-matrix-bo](../computations/dept-discipline-matrix-bo.md).
