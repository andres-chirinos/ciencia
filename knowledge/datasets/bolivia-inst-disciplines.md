---
type: Dataset
title: Especialización disciplinaria por institución científica de Bolivia
description: Desglose de 298 combinaciones institución-disciplina para las instituciones bolivianas verificadas
  con volumen, acceso abierto, citas y participación relativa interna.
resource: /datasets/bolivia-inst-disciplines/bolivia_inst_disciplines.csv
tags:
- bolivia
- institutions
- disciplines
- bibliometrics
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-bolivia-inst-disciplines
  resource: /datasets/bolivia-inst-disciplines/datapackage.yaml
  title: Data Package Frictionless de Especialización disciplinaria por institución científica de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Disciplinas por institución boliviana
      en: Bolivia institution by discipline breakdown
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
    path: /datasets/bolivia-inst-disciplines/datapackage.yaml
    sha256: c24d8bea860567b96fd82a8890612b37f4bdca8770df12db3dbd2deb62cbc1e7
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /datasets/bolivia-inst-disciplines/datapackage.yaml
    sha256: c24d8bea860567b96fd82a8890612b37f4bdca8770df12db3dbd2deb62cbc1e7
    format: yaml
  distributions:
  - path: /datasets/bolivia-inst-disciplines/bolivia_inst_disciplines.csv
    sha256: edf3e2bbc02113737d88c4be750bf987370b2228a3fbab269c3b52076b6aeffb
    media_type: text/csv
    format: csv
    byte_size: 23341
  - path: /datasets/bolivia-inst-disciplines/bolivia_inst_disciplines.parquet
    sha256: f05a7f0826ca837309da8d30875e8a08f81819f6c1d74c396ce7df5bc09ca5be
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 14538
  lineage:
  - relation: prov:wasGeneratedBy
    ref: https://github.com/andres-chirinos/ciencia/blob/main/scripts/build_processed_data.py
    engine: python
    job: build_processed_data
  - relation: prov:wasDerivedFrom
    path: /datasets/bolivia-institutions.md
  - relation: prov:wasDerivedFrom
    path: /services/openalex.md
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
  - predicate: dcat:theme
    path: /concepts/research-institution.md
  - predicate: skos:related
    path: /classifications/scientific-fields.md
  - predicate: skos:related
    path: /classifications/bolivia-departments.md
  - predicate: skos:related
    path: /crosswalks/ciencia-departamentos-a-ine-dpa.md
---

# Especialización disciplinaria por institución científica de Bolivia

Tabla relacional de grano `(institution_id, field_id)` con **298 filas** vinculada a [bolivia-institutions](./bolivia-institutions.md) y [scientific-fields](../classifications/scientific-fields.md) mediante su contrato Frictionless[^dp-bolivia-inst-disciplines]. Alimenta el perfil 360° en [institution-profile-bo](../computations/institution-profile-bo.md).
