---
type: Dataset
title: Directorio y desempeño de instituciones científicas de Bolivia
description: Indicadores bibliométricos de 25 universidades, centros y repositorios bolivianos con identificador
  ROR, departamento, producción, acceso abierto, citas e índice h estimado.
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
    sha256: c0f94d1386cd70fd6d4541090fd763486856bea198319fcb25fc136bf5262b7b
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /datasets/bolivia-institutions/datapackage.yaml
    sha256: c0f94d1386cd70fd6d4541090fd763486856bea198319fcb25fc136bf5262b7b
    format: yaml
  distributions:
  - path: /datasets/bolivia-institutions/bolivia_institutions.csv
    sha256: ae68cc1f5c3e553d682255c00d0e3b53c68626128a3138b270dde963d1b72e2b
    media_type: text/csv
    format: csv
    byte_size: 4658
  - path: /datasets/bolivia-institutions/bolivia_institutions.parquet
    sha256: 1a0ccbeeef8832bbcd260621d3ffbcc342ea559d4bf0796ae568d15f2646b199
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 13085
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
  - predicate: skos:relatedMatch
    ref: wd:Q31855
---

# Directorio y desempeño de instituciones científicas de Bolivia

Cubre 25 instituciones bolivianas en 7 departamentos activos (`La Paz`, `Cochabamba`, `Santa Cruz`, `Chuquisaca`, `Oruro`, `Beni`, `Potosí`), documentadas con su contrato Frictionless[^dp-bolivia-institutions]. La cobertura frente a los 9 departamentos INE-DPA (incluyendo `Tarija` y `Pando` con conteo `0`) se formaliza en el [crosswalk departamental](../crosswalks/ciencia-departamentos-a-ine-dpa.md).

- Variables asociadas: [`department`](../variables/department.md), [`institution_type`](../variables/institution-type.md), [`h_index_est`](../variables/h-index-est.md)
