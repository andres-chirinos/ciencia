---
type: Variable
title: Departamento de afiliación institucional
description: Nombre del departamento de Bolivia asociado a una institución científica (`bolivia_institutions`,
  9/9 departamentos) o nivel agregado nacional (`Bolivia` en 164 obras de `bolivia_works`, tratado como
  1:0).
resource: /datasets/bolivia-institutions/datapackage.yaml#bolivia_institutions_csv/department
tags:
- variable
- geography
- ine-dpa
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-inst-dept
  resource: /datasets/bolivia-institutions/datapackage.yaml
  title: Contrato Frictionless de instituciones de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Departamento
      en: Department
  relations:
  - predicate: skos:closeMatch
    path: /classifications/bolivia-departments.md
  - predicate: skos:related
    path: /variables/codigo-ine-dep.md
  - predicate: skos:related
    path: /crosswalks/ciencia-departamentos-a-ine-dpa.md
  - predicate: skos:related
    path: /rules/cobertura-territorial-nacional.md
---

# Departamento de afiliación institucional

Variable territorial textual vinculada al campo `department` del contrato de instituciones[^dp-inst-dept]. En `bolivia_institutions` cubre los 9/9 departamentos oficiales, mientras que en `bolivia_works` (341 obras atribuidas a departamentos y 164 de cobertura nacional `"Bolivia"`) las filas nacionales se resuelven explícitamente como `1:0` vía [ciencia-departamentos-a-ine-dpa](../crosswalks/ciencia-departamentos-a-ine-dpa.md).

## Advertencias de uso

Para uniones deterministas preferir [`codigo_ine_dep`](./codigo-ine-dep.md) y usar `LEFT JOIN` contra el [crosswalk departamental](../crosswalks/ciencia-departamentos-a-ine-dpa.md) conforme a [cobertura-territorial-nacional](../rules/cobertura-territorial-nacional.md).
