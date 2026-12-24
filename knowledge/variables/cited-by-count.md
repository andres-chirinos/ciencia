---
type: Variable
title: Conteo de citas acumuladas
description: Número total de citas bibliográficas recibidas por una publicación, institución, país socio
  o año; medida extensiva aditiva dentro del mismo nivel de desagregación.
resource: /datasets/bolivia-science-works/datapackage.yaml#bolivia_works_csv/cited_by_count
tags:
- variable
- citations
- bibliometrics
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.2
  at: '2026-12-24T23:30:00Z'
sources:
- id: dp-works-cit
  resource: /datasets/bolivia-science-works/datapackage.yaml
  title: Contrato Frictionless de publicaciones de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Citas acumuladas
      en: Citation count
  relations:
  - predicate: skos:related
    path: /concepts/scientific-publication.md
  - predicate: skos:related
    path: /metrics/bolivia-science-kpis.md
---

# Conteo de citas acumuladas

Medida bibliométrica de impacto vinculada al campo `cited_by_count`[^dp-works-cit]. Al cruzar instituciones coautoras o países socios puede existir doble conteo de obras compartidas.
