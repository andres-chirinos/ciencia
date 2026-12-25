---
type: Classification
title: Clasificación de modalidades de acceso abierto
description: Vocabulario controlado de los seis estados de acceso abierto utilizados en el corpus científico
  boliviano (diamante, dorado, verde, híbrido, bronce y cerrado).
resource: /classifications/oa-status/oa_status.csv
tags:
- classification
- open-access
- publishing
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-oa-status
  resource: /classifications/oa-status/datapackage.yaml
  title: Contrato Frictionless de Clasificación de modalidades de acceso abierto
x-odkn:
  labels:
    pref_label:
      es: Modalidades de acceso abierto
      en: Open Access status classification
  metadata:
  - standard: datapackage/2.0
    path: /classifications/oa-status/datapackage.yaml
    sha256: c221d81c3564d11b78c8c7d25e9a0455fc321486e8832e82edfa0eb51bc40b98
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /classifications/oa-status/datapackage.yaml
    sha256: c221d81c3564d11b78c8c7d25e9a0455fc321486e8832e82edfa0eb51bc40b98
    format: yaml
  distributions:
  - path: /classifications/oa-status/oa_status.csv
    sha256: 7775c90ae9546f5dddfe3e74a3433aba0dc914a725aa4fdc9b22850a78083b4c
    media_type: text/csv
    format: csv
    byte_size: 790
  - path: /classifications/oa-status/oa_status.parquet
    sha256: 6ad9db85df51ce9da27d9975612965cdcbb0ddaa6079769237b78d222510fd6d
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 5102
  relations:
  - predicate: skos:related
    path: /concepts/open-access.md
  - predicate: skos:related
    path: /variables/oa-status.md
---

# Clasificación de modalidades de acceso abierto

Controla los seis códigos de `oa_status` presentes en [bolivia-science-works](../datasets/bolivia-science-works.md) conforme a su contrato Frictionless[^dp-oa-status] y al concepto de [Acceso Abierto](../concepts/open-access.md).
