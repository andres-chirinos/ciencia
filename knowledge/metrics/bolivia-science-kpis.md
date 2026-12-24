---
type: Metric
title: Indicadores clave de Ciencia Abierta Bolivia
description: 'Conjunto de indicadores bibliométricos nacionales de Bolivia: publicaciones totales, tasa
  de acceso abierto, promedio de citas, instituciones activas y colaboración internacional.'
tags:
- metric
- kpi
- bolivia
- open-science
- TLP:CLEAR
status: stable
generated:
  by: biblio-okf/0.1.0
  at: '2026-11-29T17:28:29Z'
sources:
- id: comp-annual
  resource: /computations/annual-production-bo.md
  title: Cómputo de producción anual de Bolivia
- id: comp-inst
  resource: /computations/institution-ranking-bo.md
  title: Cómputo de ranking institucional de Bolivia
- id: comp-collab
  resource: /computations/international-collab-bo.md
  title: Cómputo de colaboración internacional de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Indicadores clave de Ciencia Abierta Bolivia
      en: Bolivia Open Science KPIs
  lineage:
  - relation: prov:wasDerivedFrom
    path: /computations/annual-production-bo.md
  - relation: prov:wasDerivedFrom
    path: /computations/institution-ranking-bo.md
  - relation: prov:wasDerivedFrom
    path: /computations/international-collab-bo.md
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
  - predicate: dcat:theme
    path: /concepts/open-access.md
---

# Indicadores clave de Ciencia Abierta Bolivia

Consolida las métricas principales del sistema científico boliviano a partir de los tres cómputos atestiguados del paquete:

- **Producción anual y acceso abierto**: derivado del [cómputo anual](../computations/annual-production-bo.md)[^comp-annual].
- **Desempeño institucional y cobertura departamental**: derivado del [ranking de instituciones](../computations/institution-ranking-bo.md)[^comp-inst].
- **Coautoría y redes externas**: derivado del [cómputo de colaboración internacional](../computations/international-collab-bo.md)[^comp-collab].
