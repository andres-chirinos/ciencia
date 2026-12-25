---
type: Variable
title: Índice de Ventaja Comparativa Revelada (RCA)
description: Índice adimensional no aditivo que mide la especialización relativa de un departamento en
  un campo científico frente a la estructura disciplinaria nacional de Bolivia.
resource: /datasets/bolivia-dept-disciplines/datapackage.yaml#bolivia_dept_disciplines_csv/rca_index
tags:
- variable
- disciplines
- rca
- specialization
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-dept-rca
  resource: /datasets/bolivia-dept-disciplines/datapackage.yaml
  title: Contrato Frictionless de matriz departamental de disciplinas
x-odkn:
  labels:
    pref_label:
      es: Índice de especialización (RCA)
      en: Revealed Comparative Advantage (RCA) index
  relations:
  - predicate: skos:related
    path: /datasets/bolivia-dept-disciplines.md
  - predicate: skos:related
    path: /classifications/scientific-fields.md
  - predicate: skos:related
    path: /classifications/bolivia-departments.md
---

# Índice de Ventaja Comparativa Revelada (`rca_index`)

Indicador intensivo no aditivo vinculado al campo `rca_index` de [bolivia-dept-disciplines](../datasets/bolivia-dept-disciplines.md)[^dp-dept-rca].

## Fórmula y lectura

Para el departamento `d` y la disciplina `f`:

- `RCA(d, f) = (w_df / w_d) / (w_f / w_total)`, donde `w_df` son las obras del departamento `d` en la disciplina `f`, `w_d` el total departamental, `w_f` el total nacional en la disciplina `f` y `w_total` el total nacional agregado.
- Un valor `RCA > 1.0` indica especialización comparativa del departamento en esa disciplina por encima del promedio nacional; no debe sumarse ni promediarse sin recalcular desde los conteos base.
