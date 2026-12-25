---
type: Crosswalk
title: 'Crosswalk: Instituciones Ciencia Bolivia -> ROR'
description: Correspondencia XKOS determinista de 56 entradas (47 verificadas 1:1 y 9 entradas 1:0 respaldadas
  por reglas normativas) entre identificadores institucionales OpenAlex BO y códigos ROR.
resource: /crosswalks/ciencia-instituciones-a-ror/ciencia_instituciones_a_ror.csv
tags:
- crosswalk
- xkos
- ror
- institutions
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-cw-ror
  resource: /crosswalks/ciencia-instituciones-a-ror/datapackage.yaml
  title: Contrato Frictionless del crosswalk instituciones a ROR
x-odkn:
  labels:
    pref_label:
      es: Correspondencia Instituciones -> ROR
      en: Bolivia institutions to ROR crosswalk
  metadata:
  - standard: datapackage/2.0
    path: /crosswalks/ciencia-instituciones-a-ror/datapackage.yaml
    sha256: 3d616fb032dfec58c3dd03275686a41346c2f49b0a1b42585ae57c6d440d6ae6
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /crosswalks/ciencia-instituciones-a-ror/datapackage.yaml
    sha256: 3d616fb032dfec58c3dd03275686a41346c2f49b0a1b42585ae57c6d440d6ae6
    format: yaml
  distributions:
  - path: /crosswalks/ciencia-instituciones-a-ror/ciencia_instituciones_a_ror.csv
    sha256: be46c3dc522a57f43b68deaf863f6a2150f674331698915ce75ea13bbc8552a3
    media_type: text/csv
    format: csv
    byte_size: 2572
  - path: /crosswalks/ciencia-instituciones-a-ror/ciencia_instituciones_a_ror.parquet
    sha256: ff48b160e8680bad189ec8887a693a30c810ac2246824c5798981fff68e973df
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 4961
  lineage:
  - relation: prov:used
    path: /datasets/bolivia-institutions.md
  - relation: prov:used
    path: /datasets/bolivia-institution-audit.md
  - relation: prov:used
    path: /datasets/bolivia-science-works.md
  relations:
  - predicate: dct:conformsTo
    ref: https://ror.org/
  - predicate: skos:related
    path: /variables/ror-id.md
  - predicate: skos:related
    path: /rules/cuarentena-homonimos-institucionales.md
  - predicate: skos:related
    path: /rules/afiliacion-institucional-no-mapeada.md
---

# Crosswalk: Instituciones Ciencia Bolivia -> ROR

Formaliza la equivalencia verificada[^dp-cw-ror] de **56 entradas** entre identificadores institucionales OpenAlex del observatorio y el Registro de Organizaciones de Investigación (`ROR`):

- **47 entradas `1:1`**: todas las instituciones bolivianas verificadas en [bolivia-institutions](../datasets/bolivia-institutions.md) con su identificador ROR canónico.
- **8 entradas `1:0` (homónimos en cuarentena)**: las 8 instituciones contaminadas por colisión homónima, enlazadas a [cuarentena-homonimos-institucionales](../rules/cuarentena-homonimos-institucionales.md).
- **1 entrada `1:0` (`UNMAPPED`)**: afiliaciones sin mapeo institucional persistente, enlazada a [afiliacion-institucional-no-mapeada](../rules/afiliacion-institucional-no-mapeada.md).
