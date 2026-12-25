---
type: Classification
title: Clasificación de departamentos de Bolivia (INE-DPA 01–09)
description: Vocabulario controlado de los 9 departamentos oficiales del Estado Plurinacional de Bolivia
  alineado a los códigos INE-DPA 01–09, incluyendo Tarija (06) y Pando (09).
resource: /classifications/bolivia-departments/bolivia_departments.csv
tags:
- classification
- bolivia
- ine-dpa
- departamentos
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-bolivia-departments
  resource: /classifications/bolivia-departments/datapackage.yaml
  title: Contrato Frictionless de Clasificación de departamentos de Bolivia (INE-DPA 01–09)
x-odkn:
  labels:
    pref_label:
      es: Departamentos de Bolivia (INE-DPA)
      en: Departments of Bolivia (INE-DPA)
  metadata:
  - standard: datapackage/2.0
    path: /classifications/bolivia-departments/datapackage.yaml
    sha256: 0df477aa1a306e0779dc720dd78f1e550627d766ccb1178669ea889836ad26c6
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /classifications/bolivia-departments/datapackage.yaml
    sha256: 0df477aa1a306e0779dc720dd78f1e550627d766ccb1178669ea889836ad26c6
    format: yaml
  distributions:
  - path: /classifications/bolivia-departments/bolivia_departments.csv
    sha256: 9bf9d60b8d88fc2b0490dd589932ef838111847887743af3ff01d9e3f0714af8
    media_type: text/csv
    format: csv
    byte_size: 323
  - path: /classifications/bolivia-departments/bolivia_departments.parquet
    sha256: b27a53e790dcd19b0212d1dcc990dfac57368b2c8c8cfd3889a49f4f13dfbf19
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 3879
  relations:
  - predicate: dct:conformsTo
    ref: ine-dpa:departamentos
  - predicate: dct:spatial
    path: /concepts/bolivia.md
  - predicate: skos:related
    path: /crosswalks/ciencia-departamentos-a-ine-dpa.md
  - predicate: skos:related
    path: /variables/codigo-ine-dep.md
---

# Clasificación de departamentos de Bolivia (INE-DPA 01–09)

Incluye la totalidad de los 9 departamentos de Bolivia conforme a la División Político-Administrativa del INE (`01` Chuquisaca a `09` Pando), empaquetada en su contrato Frictionless[^dp-bolivia-departments]. Todos los departamentos —incluyendo `Tarija` (`06`) y `Pando` (`09`)— cuentan ahora con instituciones verificadas en [bolivia-institutions](../datasets/bolivia-institutions.md) y cobertura en [bolivia-dept-disciplines](../datasets/bolivia-dept-disciplines.md).
