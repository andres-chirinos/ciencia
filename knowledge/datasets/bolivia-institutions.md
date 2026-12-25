---
type: Dataset
title: Directorio y desempeño de instituciones científicas de Bolivia
description: Indicadores bibliométricos de 24 universidades, centros y repositorios bolivianos verificados
  con identificador ROR, departamento, producción, acceso abierto, citas e índice h estimado.
resource: /datasets/bolivia-institutions/bolivia_institutions.csv
tags:
- bolivia
- institutions
- universities
- ror
- TLP:CLEAR
status: stable
generated:
  by: process:bolivia-science-harvester
  at: '2026-11-29T17:28:29Z'
sources:
- id: dp-bolivia-institutions
  resource: /datasets/bolivia-institutions/datapackage.yaml
  title: Data Package Frictionless de Directorio y desempeño de instituciones científicas de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Instituciones científicas de Bolivia
      en: Bolivia research institutions
  coverage:
    temporal:
      start: '2010-01-01'
      end: '2026-12-01'
      accrual_periodicity: P1W
    spatial_bbox:
    - -69.64
    - -22.9
    - -57.45
    - -9.67
  metadata:
  - standard: datapackage/2.0
    path: /datasets/bolivia-institutions/datapackage.yaml
    sha256: b510657843a813f0de5e973a6566e496810cda3f84567ec31461ea73d6fbc235
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /datasets/bolivia-institutions/datapackage.yaml
    sha256: b510657843a813f0de5e973a6566e496810cda3f84567ec31461ea73d6fbc235
    format: yaml
  distributions:
  - path: /datasets/bolivia-institutions/bolivia_institutions.csv
    sha256: 12a5a1ad92fe51d5208e66f55d400cc5d389a6b3c14a3157148da46f92433ff1
    media_type: text/csv
    format: csv
    byte_size: 4491
  - path: /datasets/bolivia-institutions/bolivia_institutions.parquet
    sha256: 71a51d9209b5bb03f5e395930f9bc6541859ca1c08e184cdb820c94f3ed4824c
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 12927
  lineage:
  - relation: prov:wasGeneratedBy
    ref: https://github.com/andres-chirinos/ciencia/blob/main/scripts/harvest_bolivia.py
    engine: python
    job: harvest_bolivia
  - relation: prov:wasDerivedFrom
    path: /services/openalex.md
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
  - predicate: dcat:theme
    path: /concepts/research-institution.md
  - predicate: skos:related
    path: /crosswalks/ciencia-departamentos-a-ine-dpa.md
  - predicate: skos:related
    path: /rules/cuarentena-homonimo-unandes.md
  - predicate: skos:relatedMatch
    ref: wd:Q31855
---

# Directorio y desempeño de instituciones científicas de Bolivia

Cubre 24 instituciones bolivianas verificadas en 7 departamentos activos (`La Paz`, `Cochabamba`, `Santa Cruz`, `Chuquisaca`, `Oruro`, `Beni`, `Potosí`), documentadas con su contrato Frictionless[^dp-bolivia-institutions]. La exclusión auditable del homónimo `I4210143738` (UNANDES) se documenta en [cuarentena-homonimo-unandes](../rules/cuarentena-homonimo-unandes.md), y la cobertura frente a los 9 departamentos INE-DPA (incluyendo `Tarija` y `Pando` con conteo `0`) en el [crosswalk departamental](../crosswalks/ciencia-departamentos-a-ine-dpa.md).

- Variables asociadas: [`department`](../variables/department.md), [`institution_type`](../variables/institution-type.md), [`h_index_est`](../variables/h-index-est.md)
