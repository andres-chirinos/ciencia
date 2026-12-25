---
type: Variable
title: Modalidad de acceso abierto
description: Categoría controlada que indica la vía de acceso abierto (`diamond`, `gold`, `green`, `hybrid`,
  `bronze`, `closed`) de cada publicación científica.
resource: /datasets/bolivia-science-works/datapackage.yaml#bolivia_works_csv/oa_status
tags:
- variable
- open-access
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-works-oa
  resource: /datasets/bolivia-science-works/datapackage.yaml
  title: Contrato Frictionless de publicaciones de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Modalidad de acceso abierto
      en: Open Access status
  relations:
  - predicate: dct:conformsTo
    path: /classifications/oa-status.md
  - predicate: skos:exactMatch
    path: /classifications/oa-status.md
  - predicate: skos:related
    path: /concepts/open-access.md
---

# Modalidad de acceso abierto

Variable categórica exacta vinculada al campo `oa_status` de publicaciones[^dp-works-oa] y gobernada por la [clasificación `oa-status`](../classifications/oa-status.md).
