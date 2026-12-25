---
type: Crosswalk
title: 'Crosswalk: Departamentos Ciencia Bolivia -> INE-DPA (01–09)'
description: Correspondencia XKOS determinista (9 entradas 1:1 y 1 entrada 1:0) entre las etiquetas departamentales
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
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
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
    sha256: ff48dbf540c0a0ffac6ce7529a21803168860384a91bdb99290197dd64868b6d
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /crosswalks/ciencia-departamentos-a-ine-dpa/datapackage.yaml
    sha256: ff48dbf540c0a0ffac6ce7529a21803168860384a91bdb99290197dd64868b6d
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
    path: /datasets/bolivia-dept-disciplines.md
  - relation: prov:used
    path: /datasets/bolivia-inst-disciplines.md
  - relation: prov:used
    path: /datasets/bolivia-inst-collaborations.md
  - relation: prov:used
    path: /datasets/bolivia-institution-audit.md
  - relation: prov:used
    path: /classifications/bolivia-departments.md
  - relation: prov:used
    ref: ine-dpa:departamentos
  relations:
  - predicate: dct:conformsTo
    ref: ine-dpa:departamentos
  - predicate: skos:related
    path: /rules/cobertura-territorial-nacional.md
  - predicate: skos:related
    path: /variables/codigo-ine-dep.md
---

# Crosswalk: Departamentos Ciencia Bolivia -> INE-DPA (01–09)

Formaliza la correspondencia auditable[^dp-cw-ine-dpa] entre las etiquetas territoriales usadas en [instituciones](../datasets/bolivia-institutions.md), [publicaciones](../datasets/bolivia-science-works.md) y las matrices territoriales derivadas frente a los códigos oficiales `01`–`09` de `datos-bo/ine-dpa`.

- **9 entradas `1:1`**: los 9 departamentos oficiales (`Chuquisaca` `01` a `Pando` `09`).
- **1 entrada `1:0`**: el agregado nacional `"Bolivia"` presente en 164 filas de `bolivia_works` sin sede departamental mapeada, referenciando normativamente [cobertura-territorial-nacional](../rules/cobertura-territorial-nacional.md).
