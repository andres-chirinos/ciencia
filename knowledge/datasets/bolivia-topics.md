---
type: Dataset
title: Disciplinas y áreas temáticas de la ciencia en Bolivia
description: Distribución de las 15 principales áreas científicas de la producción boliviana con volumen
  de obras, tasa de acceso abierto, impacto por citas y crecimiento 2015–2025.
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
  at: '2026-11-29T17:28:29Z'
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
      end: '2026-12-01'
      accrual_periodicity: P1W
    spatial_bbox:
    - -69.64
    - -22.9
    - -57.45
    - -9.67
  metadata:
  - standard: datapackage/2.0
    path: /datasets/bolivia-topics/datapackage.yaml
    sha256: 1d7b0d3dbb7860cca312679bb16e913e5fd2e67577f3541c432abab12ffea9b5
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /datasets/bolivia-topics/datapackage.yaml
    sha256: 1d7b0d3dbb7860cca312679bb16e913e5fd2e67577f3541c432abab12ffea9b5
    format: yaml
  distributions:
  - path: /datasets/bolivia-topics/bolivia_topics.csv
    sha256: c4a06715ef59d4899342774c47708a801c155c7c49f42b4c1dbe5755fd6f0fd3
    media_type: text/csv
    format: csv
    byte_size: 1415
  - path: /datasets/bolivia-topics/bolivia_topics.parquet
    sha256: 48eb9a331e492c294fee2424660d6a7f5956a4824cf8e556c39869438a1afa22
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 7820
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
    path: /concepts/scientific-publication.md
  - predicate: skos:relatedMatch
    ref: wd:Q11862829
---

# Disciplinas y áreas temáticas de la ciencia en Bolivia

Consolida las 15 áreas temáticas principales de la producción científica boliviana bajo contrato Frictionless[^dp-bolivia-topics], permitiendo comparar especialización disciplinaria, acceso abierto y dinámica de crecimiento.
