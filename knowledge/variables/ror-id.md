---
type: Variable
title: Identificador ROR institucional
description: URI persistente del Registro de Organizaciones de Investigación (`https://ror.org/<id>`)
  asignado a cada institución científica verificada de Bolivia.
resource: /datasets/bolivia-institutions/datapackage.yaml#bolivia_institutions_csv/ror_id
tags:
- variable
- institution
- ror
- identifier
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-inst-ror
  resource: /datasets/bolivia-institutions/datapackage.yaml
  title: Contrato Frictionless de instituciones de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Identificador ROR
      en: ROR institutional identifier
  relations:
  - predicate: dct:conformsTo
    ref: https://ror.org/
  - predicate: skos:related
    path: /crosswalks/ciencia-instituciones-a-ror.md
  - predicate: skos:related
    path: /concepts/research-institution.md
---

# Identificador ROR institucional

Identificador persistente de afiliación vinculado al campo `ror_id`[^dp-inst-ror] y trazado con los identificadores OpenAlex en [ciencia-instituciones-a-ror](../crosswalks/ciencia-instituciones-a-ror.md). Permite vincular el directorio institucional con perfiles públicos ORCID (`ror-org-id:`) y redes externas de ciencia abierta.
