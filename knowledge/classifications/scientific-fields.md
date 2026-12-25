---
type: Classification
title: Clasificación de campos científicos (OpenAlex 11–36)
description: Vocabulario controlado de los 26 campos disciplinares amplios de OpenAlex (códigos 11 a 36)
  con etiquetas bilingües español/inglés, gran dominio y URI de referencia.
resource: /classifications/scientific-fields/scientific_fields.csv
tags:
- classification
- disciplines
- openalex
- topics
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-scientific-fields
  resource: /classifications/scientific-fields/datapackage.yaml
  title: Contrato Frictionless de Clasificación de campos científicos (OpenAlex 11–36)
x-odkn:
  labels:
    pref_label:
      es: Campos científicos (OpenAlex)
      en: OpenAlex scientific fields
  metadata:
  - standard: datapackage/2.0
    path: /classifications/scientific-fields/datapackage.yaml
    sha256: 4addb320b296097cb5c948fea90b1eb1db5846155fe345b8c4882dab386c313f
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /classifications/scientific-fields/datapackage.yaml
    sha256: 4addb320b296097cb5c948fea90b1eb1db5846155fe345b8c4882dab386c313f
    format: yaml
  distributions:
  - path: /classifications/scientific-fields/scientific_fields.csv
    sha256: 983aec4113ee1c5c63e9162792e6cdf463b7457d4ac2aa48803013e6fc628d28
    media_type: text/csv
    format: csv
    byte_size: 2866
  - path: /classifications/scientific-fields/scientific_fields.parquet
    sha256: 9c6ece1f73200ad67b2b413ba3ca113dd0ab6355f0463b9a0d17bf6245eabca2
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 5825
  relations:
  - predicate: dct:conformsTo
    ref: openalex:fields
  - predicate: skos:related
    path: /crosswalks/ciencia-disciplinas-a-openalex.md
  - predicate: skos:related
    path: /variables/scientific-field.md
  - predicate: skos:related
    path: /datasets/bolivia-topics.md
  - predicate: skos:related
    path: /datasets/bolivia-dept-disciplines.md
  - predicate: skos:related
    path: /datasets/bolivia-inst-disciplines.md
---

# Clasificación de campos científicos (OpenAlex 11–36)

Fuente única de verdad disciplinar con los **26 campos científicos amplios** de OpenAlex descritos en su contrato Frictionless[^dp-scientific-fields]. Armoniza [bolivia-topics](../datasets/bolivia-topics.md), [bolivia-science-works](../datasets/bolivia-science-works.md), [bolivia-dept-disciplines](../datasets/bolivia-dept-disciplines.md) y [bolivia-inst-disciplines](../datasets/bolivia-inst-disciplines.md).
