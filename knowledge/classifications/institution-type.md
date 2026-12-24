---
type: Classification
title: Clasificación de tipos de institución científica
description: Vocabulario controlado de categorías organizacionales de instituciones bolivianas (universidad,
  estatal, repositorio y otra) armonizado con ROR y OpenAlex.
resource: /classifications/institution-type/institution_type.csv
tags:
- classification
- institution
- ror
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.2
  at: '2026-12-24T23:30:00Z'
sources:
- id: dp-institution-type
  resource: /classifications/institution-type/datapackage.yaml
  title: Contrato Frictionless de Clasificación de tipos de institución científica
x-odkn:
  labels:
    pref_label:
      es: Tipos de institución
      en: Research institution types
  metadata:
  - standard: datapackage/2.0
    path: /classifications/institution-type/datapackage.yaml
    sha256: f1bf609965e610f36f9b36cb2bfa46a233599576114f04cd419546e189155091
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /classifications/institution-type/datapackage.yaml
    sha256: f1bf609965e610f36f9b36cb2bfa46a233599576114f04cd419546e189155091
    format: yaml
  distributions:
  - path: /classifications/institution-type/institution_type.csv
    sha256: 17e7c0e34a813b8a861d5d080a45ff1e46a95b71e5b49c7e191386678ff4443f
    media_type: text/csv
    format: csv
    byte_size: 510
  - path: /classifications/institution-type/institution_type.parquet
    sha256: 88cbcce81b7d3c24016da1a8733dfa61356abf49eace2fb2715a3e695aa120a5
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 4405
  relations:
  - predicate: skos:related
    path: /concepts/research-institution.md
  - predicate: skos:related
    path: /variables/institution-type.md
---

# Clasificación de tipos de institución científica

Vocabulario controlado para la columna `institution_type` en [bolivia-institutions](../datasets/bolivia-institutions.md), descrito en su contrato Frictionless[^dp-institution-type].
