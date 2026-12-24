---
type: Variable
title: Tasa de colaboración internacional (%)
description: Porcentaje anual de publicaciones bolivianas con al menos una institución coautora fuera
  de Bolivia; medida intensiva no aditiva.
resource: /datasets/bolivia-annual/datapackage.yaml#bolivia_annual_csv/intl_collab_rate
tags:
- variable
- collaboration
- rate
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.2
  at: '2026-12-24T23:30:00Z'
sources:
- id: dp-annual-intl
  resource: /datasets/bolivia-annual/datapackage.yaml
  title: Contrato Frictionless de serie anual
x-odkn:
  labels:
    pref_label:
      es: Tasa de colaboración internacional
      en: International collaboration rate (%)
  relations:
  - predicate: skos:related
    path: /datasets/bolivia-collaborations.md
  - predicate: skos:related
    path: /computations/international-collab-bo.md
---

# Tasa de colaboración internacional (%)

Proporción de obras con coautoría internacional (`intl_collab_works / works_count * 100`) vinculada al contrato de serie anual[^dp-annual-intl].
