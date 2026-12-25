---
type: Rule
title: Regla de cobertura territorial nacional y cuarentena 1:0
description: Define el tratamiento obligatorio de registros con etiqueta nacional 'Bolivia' como correspondencia
  1:0 y la cobertura integral de los 9 departamentos INE-DPA (01-09) en instituciones y publicaciones.
tags:
- rule
- ine-dpa
- territorio
- data-quality
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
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

Esta regla gobierna la vinculación departamental de los datasets `bolivia_works`[^bolivia-works-dp], `bolivia_institutions`[^bolivia-inst-dp] y las matrices territoriales derivadas frente a los códigos oficiales INE-DPA (`01` a `09`).

## Reglas normativas

1. **Atribución departamental verificada y preservación `1:0`**: En `bolivia_works` (505 publicaciones verificadas), 341 obras reciben código departamental `01`–`09` de forma determinista mediante su institución principal verificada (`primary_institution_id` -> `bolivia_institutions.codigo_ine_dep`), mientras que las 164 obras con afiliación nacional o sin sede departamental mapeada conservan `department = "Bolivia"` y `codigo_ine_dep = ""`. Nunca deben forzarse a un departamento ni descartarse con `INNER JOIN`; deben resolverse vía la entrada `1:0` de [ciencia-departamentos-a-ine-dpa](../crosswalks/ciencia-departamentos-a-ine-dpa.md) con `LEFT JOIN`.
2. **Cobertura territorial completa (9/9 departamentos)**: El directorio auditado de 47 instituciones verificadas (`bolivia_institutions`) y la matriz `bolivia_dept_disciplines` cubren los 9 departamentos oficiales de la [clasificación departamental](../classifications/bolivia-departments.md), incluyendo `Tarija` (`06`) y `Pando` (`09`).
3. **Preservación de ceros a la izquierda**: Toda lectura SQL/DuckDB de códigos INE-DPA (`01`..`09`) debe preservar el tipo texto (`all_varchar=true` o `VARCHAR`) para evitar la pérdida del cero inicial.
