---
type: Classification
title: Clasificación de regiones geográficas socias (UN M49)
description: Vocabulario controlado de 6 macro-regiones internacionales (LAC, EUR, NAM, AFR, ASI, OCE)
  alineado al estándar UN M49 para armonizar redes de coautoría.
resource: /classifications/partner-regions/partner_regions.csv
tags:
- classification
- regions
- collaboration
- un-m49
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-partner-regions
  resource: /classifications/partner-regions/datapackage.yaml
  title: Contrato Frictionless de Clasificación de regiones geográficas socias (UN M49)
x-odkn:
  labels:
    pref_label:
      es: Regiones geográficas socias
      en: Partner world regions (UN M49)
  metadata:
  - standard: datapackage/2.0
    path: /classifications/partner-regions/datapackage.yaml
    sha256: 1f281dd6e8adb4326e00ff3b48c2df4a0982097cd7040c5da4882276a533eddf
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /classifications/partner-regions/datapackage.yaml
    sha256: 1f281dd6e8adb4326e00ff3b48c2df4a0982097cd7040c5da4882276a533eddf
    format: yaml
  distributions:
  - path: /classifications/partner-regions/partner_regions.csv
    sha256: 8d4ac32a50529c34a6787e5b28eb52b4a7d59b5dfefb15141cd0150e0d5c3c59
    media_type: text/csv
    format: csv
    byte_size: 593
  - path: /classifications/partner-regions/partner_regions.parquet
    sha256: 7bb77da0952d26b2686b71b6acf8c561bcbc244a96a52b9e04c8ed51b802e71e
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 4177
  relations:
  - predicate: skos:related
    path: /datasets/bolivia-collaborations.md
  - predicate: skos:related
    path: /datasets/bolivia-inst-collaborations.md
  - predicate: skos:related
    path: /concepts/bolivia.md
---

# Clasificación de regiones geográficas socias (UN M49)

Armoniza los códigos `region_code` (`LAC`, `EUR`, `NAM`, `AFR`, `ASI`, `OCE`) utilizados en [bolivia-collaborations](../datasets/bolivia-collaborations.md) y [bolivia-inst-collaborations](../datasets/bolivia-inst-collaborations.md) bajo contrato Frictionless[^dp-partner-regions].
