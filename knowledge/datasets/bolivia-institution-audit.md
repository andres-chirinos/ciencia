---
type: Dataset
title: Auditoría forense de afiliaciones institucionales de Bolivia
description: Registro auditable de 55 instituciones OpenAlex BO evaluadas (47 verificadas y 8 homónimos
  en cuarentena) con precisión muestral estimada, países en colisión y referencia normativa.
resource: /datasets/bolivia-institution-audit/bolivia_institution_audit.csv
tags:
- bolivia
- institutions
- audit
- quarantine
- data-quality
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-bolivia-institution-audit
  resource: /datasets/bolivia-institution-audit/datapackage.yaml
  title: Data Package Frictionless de Auditoría forense de afiliaciones institucionales de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Auditoría forense institucional
      en: Bolivia institutional disambiguation audit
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
    path: /datasets/bolivia-institution-audit/datapackage.yaml
    sha256: db926b0d99c56e7e91cc6cd36c7d69e0d70e92f7521ee62247990e5397338fc7
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /datasets/bolivia-institution-audit/datapackage.yaml
    sha256: db926b0d99c56e7e91cc6cd36c7d69e0d70e92f7521ee62247990e5397338fc7
    format: yaml
  distributions:
  - path: /datasets/bolivia-institution-audit/bolivia_institution_audit.csv
    sha256: 8290effb761aca34566620c85f259bc7095a6bb2e502268d34b7c4dbe6d0b5c7
    media_type: text/csv
    format: csv
    byte_size: 7379
  - path: /datasets/bolivia-institution-audit/bolivia_institution_audit.parquet
    sha256: 29c322ef72007315cafec8251d67047dbba04100845290731d9731fd621836fb
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 12031
  lineage:
  - relation: prov:wasGeneratedBy
    ref: https://github.com/andres-chirinos/ciencia/blob/main/scripts/build_processed_data.py
    engine: python
    job: build_processed_data
  - relation: prov:wasDerivedFrom
    path: /datasets/bolivia-institutions.md
  - relation: prov:wasDerivedFrom
    path: /services/openalex.md
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
  - predicate: dcat:theme
    path: /concepts/research-institution.md
  - predicate: skos:related
    path: /crosswalks/ciencia-instituciones-a-ror.md
  - predicate: skos:related
    path: /crosswalks/ciencia-departamentos-a-ine-dpa.md
  - predicate: skos:related
    path: /rules/cuarentena-homonimos-institucionales.md
  - predicate: skos:related
    path: /rules/cuarentena-homonimo-unandes.md
---

# Auditoría forense de afiliaciones institucionales de Bolivia

Registra de manera transparente y reproducible las **55 instituciones OpenAlex `BO` auditadas** (**47 `verified`** + **8 `quarantined_homonym`**) bajo contrato Frictionless[^dp-bolivia-institution-audit], consignando precisión muestral estimada, países homónimos en colisión (`homonym_countries`), archivo de cuarentena y enlace normativo a [cuarentena-homonimos-institucionales](../rules/cuarentena-homonimos-institucionales.md).
