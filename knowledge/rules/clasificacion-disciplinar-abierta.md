---
type: Rule
title: Regla de clasificación disciplinar abierta (1:0)
description: Define el manejo explícito 1:0 para publicaciones aún no asignadas a uno de los 26 campos
  científicos de OpenAlex dentro del crosswalk disciplinar.
tags:
- rule
- disciplines
- openalex
- data-quality
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: cw-disc-dp
  resource: /crosswalks/ciencia-disciplinas-a-openalex/datapackage.yaml
  title: Contrato Frictionless del crosswalk disciplinas a OpenAlex
- id: cls-fields-dp
  resource: /classifications/scientific-fields/datapackage.yaml
  title: Contrato Frictionless de la clasificación de campos científicos
x-odkn:
  labels:
    pref_label:
      es: Clasificación disciplinar abierta (1:0)
      en: Open disciplinary classification 1:0 rule
  relations:
  - predicate: skos:related
    path: /crosswalks/ciencia-disciplinas-a-openalex.md
  - predicate: skos:related
    path: /classifications/scientific-fields.md
  - predicate: skos:related
    path: /variables/scientific-field.md
---

# Regla de clasificación disciplinar abierta (`1:0`)

## Alcance

Respalda la entrada explícita `source_code = "Unclassified"` (`cardinality = 1:0`, `target_code = ""`) del crosswalk [ciencia-disciplinas-a-openalex](../crosswalks/ciencia-disciplinas-a-openalex.md)[^cw-disc-dp] frente a los 26 campos oficiales de [scientific-fields](../classifications/scientific-fields.md)[^cls-fields-dp].

## Reglas normativas

1. **Cero imputación arbitraria**: Las publicaciones cosechadas desde SciELO Bolivia, arXiv o Crossref que todavía no poseen un campo OpenAlex asignado conservan `field_id = ""` o la etiqueta explícita `Unclassified` hasta contar con clasificación verificable.
2. **Integridad en agregaciones**: Los cruces entre `bolivia_works` y `scientific_fields` deben emplear `LEFT JOIN` para contabilizar explícitamente las obras sin clasificación disciplinar.
