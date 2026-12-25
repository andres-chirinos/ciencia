---
type: Variable
title: Conteo de fuentes corroborantes
description: Número entero (>= 1) de fuentes bibliográficas independientes que confirman una misma publicación
  verificada dentro del corpus nacional.
resource: /datasets/bolivia-science-works/datapackage.yaml#bolivia_works_csv/sources_count
tags:
- variable
- corroboration
- provenance
- data-quality
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-works-corr
  resource: /datasets/bolivia-science-works/datapackage.yaml
  title: Contrato Frictionless de publicaciones de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Fuentes corroborantes
      en: Corroborating sources count
  relations:
  - predicate: skos:related
    path: /rules/corroboracion-multifuente.md
  - predicate: skos:related
    path: /datasets/bolivia-source-coverage.md
---

# Conteo de fuentes corroborantes

Medida de respaldo bibliográfico vinculada al campo `sources_count`[^dp-works-corr]. Un valor `>= 2` indica confirmación cruzada entre catálogos independientes según la [regla de corroboración multifuente](../rules/corroboracion-multifuente.md); en el corte actual, 340/505 publicaciones (`67.33%`) cumplen este criterio.
