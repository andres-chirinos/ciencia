---
type: Metric
title: Indicadores clave de Ciencia Abierta Bolivia
description: Conjunto de indicadores bibliométricos nacionales, territoriales, institucionales y de corroboración
  multifuente de Bolivia derivados de los siete cómputos atestiguados del paquete.
tags:
- metric
- kpi
- bolivia
- open-science
- TLP:CLEAR
status: stable
generated:
  by: biblio-okf/0.1.0
  at: '2026-12-25T01:37:20Z'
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
- id: comp-dept-disc
  resource: /computations/dept-discipline-matrix-bo.md
  title: Cómputo de matriz departamental por disciplina
- id: comp-inst-prof
  resource: /computations/institution-profile-bo.md
  title: Cómputo de perfil institucional integral
- id: comp-src-corr
  resource: /computations/source-corroboration-bo.md
  title: Cómputo de corroboración multifuente
- id: comp-works-terr
  resource: /computations/works-territorial-coverage-bo.md
  title: Cómputo de cobertura territorial con preservación 1:0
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
  - relation: prov:wasDerivedFrom
    path: /computations/dept-discipline-matrix-bo.md
  - relation: prov:wasDerivedFrom
    path: /computations/institution-profile-bo.md
  - relation: prov:wasDerivedFrom
    path: /computations/source-corroboration-bo.md
  - relation: prov:wasDerivedFrom
    path: /computations/works-territorial-coverage-bo.md
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
  - predicate: dcat:theme
    path: /concepts/open-access.md
---

# Indicadores clave de Ciencia Abierta Bolivia

Consolida las métricas principales del sistema científico boliviano a partir de los siete cómputos atestiguados del paquete:

- **Producción anual y acceso abierto**: derivado del [cómputo anual](../computations/annual-production-bo.md)[^comp-annual] (19,975 obras limpias 2010–2026, 80.42% acceso abierto, 48.54% colaboración internacional).
- **Desempeño institucional y cobertura 9/9 departamentos**: derivado del [ranking de instituciones](../computations/institution-ranking-bo.md)[^comp-inst] y del [perfil institucional integral](../computations/institution-profile-bo.md)[^comp-inst-prof] (47 instituciones verificadas, 24,132 perfiles ORCID).
- **Coautoría y redes externas**: derivado del [cómputo de colaboración internacional](../computations/international-collab-bo.md)[^comp-collab] (25 países socios limpios).
- **Especialización territorial por disciplina (RCA)**: derivado de la [matriz departamental por disciplina](../computations/dept-discipline-matrix-bo.md)[^comp-dept-disc].
- **Corroboración multifuente y SciELO Bolivia**: derivado del [cómputo de corroboración multifuente](../computations/source-corroboration-bo.md)[^comp-src-corr] (340/505 = 67.33% corroboradas, 86 artículos SciELO Bolivia diamante).
- **Cobertura territorial del corpus (`1:1` + `1:0`)**: derivado del [cómputo de cobertura territorial](../computations/works-territorial-coverage-bo.md)[^comp-works-terr] (341 obras departamentales + 164 nacionales `1:0`).
