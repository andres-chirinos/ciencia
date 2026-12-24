---
type: Crosswalk
title: 'Crosswalk: Departamentos Ciencia Bolivia -> INE-DPA (01–09)'
description: Correspondencia determinista (9 entradas 1:1 y 1 entrada 1:0) entre las etiquetas departamentales
  del observatorio científico y los códigos oficiales INE-DPA 01–09.
resource: /crosswalks/ciencia-departamentos-a-ine-dpa/ciencia_departamentos_a_ine_dpa.csv
tags:
- crosswalk
- xkos
- ine-dpa
- departamentos
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.2
  at: '2026-12-24T23:30:00Z'
sources:
- id: dp-cw-ine-dpa
  resource: /crosswalks/ciencia-departamentos-a-ine-dpa/datapackage.yaml
  title: Contrato Frictionless del crosswalk departamental INE-DPA
x-odkn:
  labels:
    pref_label:
      es: Correspondencia Departamentos -> INE-DPA
      en: Bolivia departments to INE-DPA crosswalk
  metadata:
  - standard: datapackage/2.0
    path: /crosswalks/ciencia-departamentos-a-ine-dpa/datapackage.yaml
    sha256: 1d5f01c60e5ed00aa166f7c259c5b56c723ca8a040aa11781f44de5106469dab
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /crosswalks/ciencia-departamentos-a-ine-dpa/datapackage.yaml
    sha256: 1d5f01c60e5ed00aa166f7c259c5b56c723ca8a040aa11781f44de5106469dab
    format: yaml
  distributions:
  - path: /crosswalks/ciencia-departamentos-a-ine-dpa/ciencia_departamentos_a_ine_dpa.csv
    sha256: 5a129971ddeb8b07149fcc4b18bb20909457b78cc46f949f8c9d2bc2c24b83e1
    media_type: text/csv
    format: csv
    byte_size: 383
  - path: /crosswalks/ciencia-departamentos-a-ine-dpa/ciencia_departamentos_a_ine_dpa.parquet
    sha256: 4bfb4af642c842e86f19c6e01de8d9ad30ba6f1ad438872bd36ab27c00b8e1fa
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 4001
  lineage:
  - relation: prov:used
    path: /datasets/bolivia-institutions.md
  - relation: prov:used
    path: /datasets/bolivia-science-works.md
  - relation: prov:used
    path: /classifications/bolivia-departments.md
  - relation: prov:used
    ref: ine-dpa:departamentos
  relations:
  - predicate: dct:conformsTo
    ref: ine-dpa:departamentos
  - predicate: skos:related
    path: /rules/cobertura-territorial-nacional.md
---

# Crosswalk: Departamentos Ciencia Bolivia -> INE-DPA (01–09)

Formaliza la correspondencia auditable[^dp-cw-ine-dpa] entre las etiquetas territoriales usadas en [instituciones](../datasets/bolivia-institutions.md) y [publicaciones](../datasets/bolivia-science-works.md) frente a los códigos oficiales `01`–`09` de `datos-bo/ine-dpa`.

- **9 entradas `1:1`**: los 9 departamentos oficiales (`Chuquisaca` `01` a `Pando` `09`).
- **1 entrada `1:0`**: el agregado nacional `"Bolivia"` de `bolivia_works` (180 filas), referenciando normativamente [cobertura-territorial-nacional](../rules/cobertura-territorial-nacional.md).
