---
type: Variable
title: Departamento de afiliación institucional
description: Nombre del departamento de Bolivia asociado a una institución científica (`bolivia_institutions`)
  o nivel agregado nacional (`Bolivia` en `bolivia_works`, tratado como 1:0).
resource: /datasets/bolivia-institutions/datapackage.yaml#bolivia_institutions_csv/department
tags:
- variable
- geography
- ine-dpa
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.2
  at: '2026-12-24T23:30:00Z'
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
    path: /crosswalks/ciencia-departamentos-a-ine-dpa.md
  - predicate: skos:related
    path: /rules/cobertura-territorial-nacional.md
---

# Departamento de afiliación institucional

Variable territorial vinculada al campo `department` del contrato de instituciones[^dp-inst-dept]. En `bolivia_institutions` cubre 7 de los 9 departamentos INE-DPA (`Tarija` y `Pando` tienen conteo `0`), mientras que en `bolivia_works` contiene el agregado nacional `"Bolivia"` que se resuelve explícitamente como `1:0` vía [ciencia-departamentos-a-ine-dpa](../crosswalks/ciencia-departamentos-a-ine-dpa.md).

## Advertencias de uso

Usar `LEFT JOIN` contra el [crosswalk departamental](../crosswalks/ciencia-departamentos-a-ine-dpa.md) y consultar la [regla de cobertura territorial](../rules/cobertura-territorial-nacional.md) antes de agrupar por departamento.
