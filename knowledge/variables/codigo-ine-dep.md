---
type: Variable
title: Código departamental INE-DPA (01–09)
description: Código oficial de dos dígitos con cero a la izquierda (`01` Chuquisaca a `09` Pando) conforme
  a la División Político-Administrativa del INE Bolivia.
resource: /datasets/bolivia-institutions/datapackage.yaml#bolivia_institutions_csv/codigo_ine_dep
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
- id: dp-inst-ine-dep
  resource: /datasets/bolivia-institutions/datapackage.yaml
  title: Contrato Frictionless de instituciones de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Código departamental INE-DPA
      en: INE-DPA department code (01-09)
  relations:
  - predicate: dct:conformsTo
    path: /classifications/bolivia-departments.md
  - predicate: skos:exactMatch
    path: /classifications/bolivia-departments.md
  - predicate: dct:conformsTo
    ref: ine-dpa:departamentos
  - predicate: skos:related
    path: /crosswalks/ciencia-departamentos-a-ine-dpa.md
---

# Código departamental INE-DPA (`01`–`09`)

Clave territorial canónica de tipo texto (`string`) vinculada a `codigo_ine_dep`[^dp-inst-ine-dep] y gobernada exactamente por [bolivia-departments](../classifications/bolivia-departments.md) y `datos-bo/ine-dpa`. Permite uniones estrictas entre `bolivia_institutions`, `bolivia_works`, `bolivia_dept_disciplines`, `bolivia_inst_disciplines` y `bolivia_inst_collaborations`.

## Advertencias de uso

Leer siempre como texto (`all_varchar=true` en DuckDB) para preservar el cero inicial (`01`..`09`). En `bolivia_works`, el valor vacío `""` indica registro de alcance nacional `1:0`.
