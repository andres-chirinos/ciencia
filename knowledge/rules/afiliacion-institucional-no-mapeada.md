---
type: Rule
title: Regla de afiliación institucional no mapeada (1:0)
description: Define el manejo explícito 1:0 para obras bolivianas cuya afiliación institucional no cuenta
  con identificador OpenAlex/ROR verificado en el crosswalk institucional.
tags:
- rule
- ror
- institutions
- data-quality
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: cw-ror-unmapped
  resource: /crosswalks/ciencia-instituciones-a-ror/datapackage.yaml
  title: Contrato Frictionless del crosswalk instituciones a ROR
- id: works-dp-unmapped
  resource: /datasets/bolivia-science-works/datapackage.yaml
  title: Contrato Frictionless de publicaciones científicas de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Afiliación institucional no mapeada (1:0)
      en: Unmapped institutional affiliation 1:0 rule
  relations:
  - predicate: skos:related
    path: /crosswalks/ciencia-instituciones-a-ror.md
  - predicate: skos:related
    path: /datasets/bolivia-science-works.md
  - predicate: skos:related
    path: /variables/ror-id.md
---

# Regla de afiliación institucional no mapeada (`1:0`)

## Alcance

Respalda la fila explícita `source_code = "UNMAPPED"` (`cardinality = 1:0`, `target_code = ""`) del crosswalk [ciencia-instituciones-a-ror](../crosswalks/ciencia-instituciones-a-ror.md)[^cw-ror-unmapped].

## Reglas normativas

1. **Prohibición de asignación sintética**: Cuando una publicación de `bolivia_works`[^works-dp-unmapped] proviene de fuentes sin identificador institucional persistente (por ejemplo, artículos regionales o preimpresiones con afiliación libre) o corresponde a una entidad fuera del directorio ROR verificado, `primary_institution_id` y `primary_ror_id` deben permanecer vacíos (`""`).
2. **Preservación en uniones analíticas**: Todo cruce contra `bolivia_institutions` o `ciencia_instituciones_a_ror` debe utilizar `LEFT JOIN` para no descartar silenciosamente obras válidas del corpus nacional.
