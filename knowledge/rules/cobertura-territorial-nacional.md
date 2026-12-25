---
type: Rule
title: Regla de cobertura territorial nacional y cuarentena 1:0
description: Define el tratamiento obligatorio de registros con etiqueta nacional 'Bolivia' como correspondencia
  1:0 y la representación explícita de departamentos con cero instituciones registradas (Tarija 06 y Pando
  09).
tags:
- rule
- ine-dpa
- territorio
- data-quality
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.2
  at: '2026-12-24T23:30:00Z'
sources:
- id: bolivia-works-dp
  resource: /datasets/bolivia-science-works/datapackage.yaml
  title: Contrato Frictionless de publicaciones científicas de Bolivia
- id: bolivia-inst-dp
  resource: /datasets/bolivia-institutions/datapackage.yaml
  title: Contrato Frictionless de instituciones científicas de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Cobertura territorial nacional (1:0)
      en: National territorial coverage and 1:0 quarantine rule
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
  - predicate: dct:conformsTo
    ref: ine-dpa:departamentos
  - predicate: skos:related
    path: /crosswalks/ciencia-departamentos-a-ine-dpa.md
---

# Regla de cobertura territorial nacional y cuarentena `1:0`

## Alcance

Esta regla gobierna la vinculación departamental de los datasets `bolivia_works`[^bolivia-works-dp] y `bolivia_institutions`[^bolivia-inst-dp] frente a los códigos oficiales INE-DPA (`01` a `09`).

## Reglas normativas

1. **Preservación de agregados nacionales (`1:0`)**: Las 168 filas verificadas de `bolivia_works` registran el literal `"Bolivia"` en `department` porque la afiliación de cosecha corresponde al nivel país. Nunca debe forzarse a un departamento específico ni descartarse con un `INNER JOIN`; debe resolverse mediante la entrada `1:0` del crosswalk [ciencia-departamentos-a-ine-dpa](../crosswalks/ciencia-departamentos-a-ine-dpa.md) y conservarse explícitamente en `LEFT JOIN`.
2. **Representación explícita de ceros territoriales**: El directorio de 24 instituciones verificadas (`bolivia_institutions`) cubre 7 departamentos (`La Paz`, `Cochabamba`, `Santa Cruz`, `Chuquisaca`, `Oruro`, `Beni`, `Potosí`). Los departamentos `06` (`Tarija`) y `09` (`Pando`) deben mantenerse explícitamente en la [clasificación departamental](../classifications/bolivia-departments.md) y en las visualizaciones territoriales con conteo `0`.
3. **Preservación de ceros a la izquierda**: Toda lectura SQL/DuckDB de códigos INE-DPA (`01`..`09`) debe preservar el tipo texto (`all_varchar=true` o `VARCHAR`) para evitar la pérdida del cero inicial.
