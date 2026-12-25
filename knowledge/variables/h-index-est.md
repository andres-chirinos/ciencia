---
type: Variable
title: Índice h estimado institucional
description: Estimación del índice h institucional calculada sobre la distribución de citas observadas;
  medida no aditiva.
resource: /datasets/bolivia-institutions/datapackage.yaml#bolivia_institutions_csv/h_index_est
tags:
- variable
- institutions
- bibliometrics
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-inst-h
  resource: /datasets/bolivia-institutions/datapackage.yaml
  title: Contrato Frictionless de instituciones de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Índice h estimado
      en: Estimated institutional h-index
  relations:
  - predicate: skos:related
    path: /concepts/research-institution.md
  - predicate: skos:related
    path: /computations/institution-ranking-bo.md
---

# Índice h estimado institucional

Indicador no aditivo de productividad e impacto institucional vinculado al campo `h_index_est`[^dp-inst-h]. No debe sumarse al agregar departamentos.
