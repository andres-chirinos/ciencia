---
type: Classification
title: Clasificación de tipos de publicación científica
description: Vocabulario controlado de los 11 tipos documentales presentes en el corpus bibliográfico
  boliviano (artículo, preimpresión, revisión, libro, ponencia, tesis, entre otros).
resource: /classifications/work-type/work_type.csv
tags:
- classification
- publication
- work-type
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-work-type
  resource: /classifications/work-type/datapackage.yaml
  title: Contrato Frictionless de Clasificación de tipos de publicación científica
x-odkn:
  labels:
    pref_label:
      es: Tipos de publicación
      en: Scholarly work types
  metadata:
  - standard: datapackage/2.0
    path: /classifications/work-type/datapackage.yaml
    sha256: 68c6bf69022b50be524ab5ba731c9ae71a64b52deeb0d30ddea597fbac2e1c58
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /classifications/work-type/datapackage.yaml
    sha256: 68c6bf69022b50be524ab5ba731c9ae71a64b52deeb0d30ddea597fbac2e1c58
    format: yaml
  distributions:
  - path: /classifications/work-type/work_type.csv
    sha256: 7ba63019d22c6176c23b997b5b89c9062fa1f294670ea0d252d74233252ab611
    media_type: text/csv
    format: csv
    byte_size: 1149
  - path: /classifications/work-type/work_type.parquet
    sha256: 051685c61f5a5ed598005310ec7aeca7b8317d59f2abb9bdd03d8de75d862ce4
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 4872
  relations:
  - predicate: skos:related
    path: /concepts/scientific-publication.md
  - predicate: skos:related
    path: /variables/work-type.md
---

# Clasificación de tipos de publicación científica

Controla los 11 valores documentales de `work_type` observados en [bolivia-science-works](../datasets/bolivia-science-works.md) conforme a su contrato Frictionless[^dp-work-type].
