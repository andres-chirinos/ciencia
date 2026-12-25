---
type: Variable
title: Tipo de institución científica
description: Categoría institucional (`education`, `government`, `archive`, `other`) según taxonomía ROR/OpenAlex.
resource: /datasets/bolivia-institutions/datapackage.yaml#bolivia_institutions_csv/institution_type
tags:
- variable
- institution
- ror
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-inst-type
  resource: /datasets/bolivia-institutions/datapackage.yaml
  title: Contrato Frictionless de instituciones de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Tipo de institución
      en: Institution type
  relations:
  - predicate: dct:conformsTo
    path: /classifications/institution-type.md
  - predicate: skos:exactMatch
    path: /classifications/institution-type.md
  - predicate: skos:related
    path: /concepts/research-institution.md
---

# Tipo de institución científica

Variable categórica exacta vinculada al campo `institution_type` de instituciones[^dp-inst-type] y gobernada por la [clasificación `institution-type`](../classifications/institution-type.md).
