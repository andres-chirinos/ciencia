---
type: Variable
title: Campo científico (OpenAlex)
description: Identificador numérico controlado (`11`–`36`) del campo disciplinar amplio según la taxonomía
  abierta de OpenAlex.
resource: /datasets/bolivia-topics/datapackage.yaml#bolivia_topics_csv/topic_id
tags:
- variable
- disciplines
- openalex
- topics
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-topics-field
  resource: /datasets/bolivia-topics/datapackage.yaml
  title: Contrato Frictionless de disciplinas científicas de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Campo científico
      en: OpenAlex scientific field
  relations:
  - predicate: dct:conformsTo
    path: /classifications/scientific-fields.md
  - predicate: skos:exactMatch
    path: /classifications/scientific-fields.md
  - predicate: skos:related
    path: /crosswalks/ciencia-disciplinas-a-openalex.md
---

# Campo científico (OpenAlex)

Variable categórica exacta vinculada al identificador disciplinar de `bolivia_topics`[^dp-topics-field] y gobernada por la [clasificación `scientific-fields`](../classifications/scientific-fields.md). Se reutiliza como `field_id` en `bolivia_works`, `bolivia_dept_disciplines` y `bolivia_inst_disciplines`.
