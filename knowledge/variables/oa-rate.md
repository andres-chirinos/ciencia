---
type: Variable
title: Tasa de acceso abierto (%)
description: Porcentaje de publicaciones disponibles en acceso abierto respecto al total de obras; medida
  intensiva no aditiva que debe recalcularse desde numerador y denominador.
resource: /datasets/bolivia-annual/datapackage.yaml#bolivia_annual_csv/oa_rate
tags:
- variable
- open-access
- rate
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.2
  at: '2026-12-24T23:30:00Z'
sources:
- id: dp-annual-oa
  resource: /datasets/bolivia-annual/datapackage.yaml
  title: Contrato Frictionless de serie anual
x-odkn:
  labels:
    pref_label:
      es: Tasa de acceso abierto
      en: Open Access rate (%)
  relations:
  - predicate: skos:related
    path: /concepts/open-access.md
  - predicate: skos:related
    path: /metrics/bolivia-science-kpis.md
---

# Tasa de acceso abierto (%)

Indicador intensivo (`oa_works_count / works_count * 100`) vinculado al contrato de serie anual[^dp-annual-oa]. No debe sumarse ni promediarse sin ponderación al agregar períodos.
