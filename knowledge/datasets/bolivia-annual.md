---
type: Dataset
title: Serie anual de producción científica de Bolivia (2010–2026)
description: Serie temporal anual con totales de publicaciones, acceso abierto, citas, colaboración internacional
  e instituciones activas en Bolivia.
resource: /datasets/bolivia-annual/bolivia_annual.csv
tags:
- bolivia
- annual
- time-series
- open-science
- TLP:CLEAR
status: stable
generated:
  by: process:bolivia-science-harvester
  at: '2026-11-29T17:28:29Z'
sources:
- id: dp-bolivia-annual
  resource: /datasets/bolivia-annual/datapackage.yaml
  title: Data Package Frictionless de Serie anual de producción científica de Bolivia (2010–2026)
x-odkn:
  labels:
    pref_label:
      es: Serie anual científica de Bolivia
      en: Bolivia annual scientific production
  coverage:
    temporal:
      start: '2010-01-01'
      end: '2026-12-31'
      accrual_periodicity: P1W
    spatial_bbox:
    - -69.64
    - -22.9
    - -57.45
    - -9.67
  metadata:
  - standard: datapackage/2.0
    path: /datasets/bolivia-annual/datapackage.yaml
    sha256: 5c3e0cad663a5abacd54421f4ee7e7d6e7817bcc2340932f6c2f73816ddf6ce4
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /datasets/bolivia-annual/datapackage.yaml
    sha256: 5c3e0cad663a5abacd54421f4ee7e7d6e7817bcc2340932f6c2f73816ddf6ce4
    format: yaml
  distributions:
  - path: /datasets/bolivia-annual/bolivia_annual.csv
    sha256: 35070cd7a51ce388c915137953483fdc23f4ba6f8a253415713bf8bdea8704d2
    media_type: text/csv
    format: csv
    byte_size: 952
  - path: /datasets/bolivia-annual/bolivia_annual.parquet
    sha256: 47c8f63cb4778019c4a75bec2f1016ae9681a6cbe09e769c50c1a791033b76d8
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 7413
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
  - predicate: dcat:theme
    path: /concepts/open-access.md
  - predicate: skos:relatedMatch
    ref: wd:Q750
---

# Serie anual de producción científica de Bolivia (2010–2026)

Serie agregada anual del sistema científico boliviano entre 2010 y 2026, respaldada por su contrato Frictionless[^dp-bolivia-annual]. Sirve de fuente directa para el cómputo atestiguado de [producción anual](../computations/annual-production-bo.md) y los [indicadores clave](../metrics/bolivia-science-kpis.md).

- Variables asociadas: [`oa_rate`](../variables/oa-rate.md), [`intl_collab_rate`](../variables/intl-collab-rate.md)
