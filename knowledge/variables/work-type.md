---
type: Variable
title: Tipo de publicación científica
description: Tipología documental (`article`, `preprint`, `review`, `book`, `report`, `dataset`, entre
  otros) de cada registro del corpus boliviano.
resource: /datasets/bolivia-science-works/datapackage.yaml#bolivia_works_csv/work_type
tags:
- variable
- publication
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.2
  at: '2026-12-24T23:30:00Z'
sources:
- id: dp-works-type
  resource: /datasets/bolivia-science-works/datapackage.yaml
  title: Contrato Frictionless de publicaciones de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Tipo de publicación
      en: Work type
  relations:
  - predicate: dct:conformsTo
    path: /classifications/work-type.md
  - predicate: skos:exactMatch
    path: /classifications/work-type.md
  - predicate: skos:related
    path: /concepts/scientific-publication.md
---

# Tipo de publicación científica

Variable categórica exacta vinculada al campo `work_type` de publicaciones[^dp-works-type] y gobernada por la [clasificación `work-type`](../classifications/work-type.md).
