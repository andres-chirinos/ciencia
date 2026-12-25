---
type: Dataset
title: Disciplinas y áreas temáticas de la ciencia en Bolivia
description: Distribución homonym-free de las 18 principales áreas científicas de la producción boliviana
  con volumen de obras, tasa real de acceso abierto, impacto por citas y crecimiento observado 2015–2025.
resource: /datasets/bolivia-topics/bolivia_topics.csv
tags:
- bolivia
- topics
- disciplines
- bibliometrics
- TLP:CLEAR
status: stable
generated:
  by: process:bolivia-science-harvester
  at: '2026-12-25T01:37:20Z'
sources:
- id: dp-bolivia-topics
  resource: /datasets/bolivia-topics/datapackage.yaml
  title: Data Package Frictionless de Disciplinas y áreas temáticas de la ciencia en Bolivia
x-odkn:
  labels:
    pref_label:
      es: Disciplinas científicas de Bolivia
      en: Bolivia scientific disciplines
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
    path: /datasets/bolivia-topics/datapackage.yaml
    sha256: b34f51ffdee0c98af57ec1e22133bc9a875d8742913e6e9a637bed4d4eb5e780
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /datasets/bolivia-topics/datapackage.yaml
    sha256: b34f51ffdee0c98af57ec1e22133bc9a875d8742913e6e9a637bed4d4eb5e780
    format: yaml
  distributions:
  - path: /datasets/bolivia-topics/bolivia_topics.csv
    sha256: 1db54a4e2db56906ea93195b4cee74394968e838d1ac67db098559690ec689fa
    media_type: text/csv
    format: csv
    byte_size: 1639
  - path: /datasets/bolivia-topics/bolivia_topics.parquet
    sha256: a619ef8c17ed8566a767d82fee8126eb2c42a1ebd5a5e75ec486f8ea6047aae3
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 8277
  lineage:
  - relation: prov:wasGeneratedBy
    ref: https://github.com/andres-chirinos/ciencia/blob/main/scripts/build_processed_data.py
    engine: python
    job: build_processed_data
  - relation: prov:wasDerivedFrom
    path: /services/openalex.md
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
  - predicate: dcat:theme
    path: /concepts/scientific-publication.md
  - predicate: skos:related
    path: /classifications/scientific-fields.md
  - predicate: skos:related
    path: /crosswalks/ciencia-disciplinas-a-openalex.md
  - predicate: skos:relatedMatch
    ref: wd:Q11862829
---

# Disciplinas y áreas temáticas de la ciencia en Bolivia

Consolida las **18 áreas científicas** principales de la producción boliviana libre de homónimos bajo contrato Frictionless[^dp-bolivia-topics], enlazadas por `topic_id` a [scientific-fields](../classifications/scientific-fields.md) y al crosswalk [ciencia-disciplinas-a-openalex](../crosswalks/ciencia-disciplinas-a-openalex.md).

- Variable asociada: [`scientific_field`](../variables/scientific-field.md)
