---
type: Attested Computation
title: Perfil bibliométrico integral por institución boliviana
description: Consulta SQL en DuckDB que integra métricas institucionales, departamento INE-DPA, especialización
  disciplinaria y red de socios internacionales para una institución verificada.
tags:
- computation
- duckdb
- institutions
- profile
- bolivia
- TLP:CLEAR
status: draft
runtime: duckdb
parameters:
- name: institution_id
  type: string
  required: true
executor:
  resource: /skills/run-duckdb.md
  receipt:
  - executed_sql
  - row_count
  - columns
attester:
  resource: /attesters/sql_equality.py
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: ds-inst-prof-csv
  resource: /datasets/bolivia-institutions/bolivia_institutions.csv
  title: Directorio de instituciones científicas de Bolivia
- id: ds-inst-disc-csv
  resource: /datasets/bolivia-inst-disciplines/bolivia_inst_disciplines.csv
  title: Disciplinas por institución boliviana
- id: ds-inst-collab-csv
  resource: /datasets/bolivia-inst-collaborations/bolivia_inst_collaborations.csv
  title: Colaboración internacional por institución
- id: cls-dept-prof-csv
  resource: /classifications/bolivia-departments/bolivia_departments.csv
  title: Clasificación de departamentos INE-DPA (01-09)
x-odkn:
  labels:
    pref_label:
      es: Perfil bibliométrico integral por institución boliviana
      en: institution-profile-bo
  lineage:
  - relation: prov:used
    path: /datasets/bolivia-institutions.md
  - relation: prov:used
    path: /datasets/bolivia-inst-disciplines.md
  - relation: prov:used
    path: /datasets/bolivia-inst-collaborations.md
  - relation: prov:used
    path: /classifications/bolivia-departments.md
  relations:
  - predicate: dct:spatial
    path: /concepts/bolivia.md
  - predicate: skos:related
    path: /concepts/research-institution.md
---

# Perfil bibliométrico integral por institución boliviana

Construye el perfil 360° de una institución verificada combinando `bolivia_institutions`[^ds-inst-prof-csv], `bolivia_departments`[^cls-dept-prof-csv] (`all_varchar=true`), `bolivia_inst_disciplines`[^ds-inst-disc-csv] y `bolivia_inst_collaborations`[^ds-inst-collab-csv], ejecutado en DuckDB conforme a la [guía de ejecución](../skills/run-duckdb.md).

# Computation

```sql
WITH disc_summary AS (
  SELECT
    institution_id,
    COUNT(DISTINCT field_id) AS active_fields_count
  FROM inst_disciplines
  GROUP BY institution_id
),
collab_summary AS (
  SELECT
    institution_id,
    COUNT(DISTINCT country_code) AS partner_countries_count,
    SUM(shared_works_count) AS total_shared_works
  FROM inst_collaborations
  GROUP BY institution_id
)
SELECT
  i.institution_id,
  i.name,
  i.short_name,
  i.ror_id,
  i.codigo_ine_dep,
  d.label_es AS department,
  d.sigla,
  i.institution_type,
  i.works_count,
  i.oa_works_count,
  i.oa_rate,
  i.cited_by_count,
  i.h_index_est,
  i.intl_collab_rate,
  i.orcid_researchers_count,
  i.scielo_works_count,
  i.corpus_works_count,
  COALESCE(ds.active_fields_count, 0) AS active_fields_count,
  COALESCE(cs.partner_countries_count, 0) AS partner_countries_count,
  COALESCE(cs.total_shared_works, 0) AS total_shared_works
FROM institutions AS i
LEFT JOIN bolivia_departments AS d
  ON i.codigo_ine_dep = d.ine_dpa_code
LEFT JOIN disc_summary AS ds
  ON i.institution_id = ds.institution_id
LEFT JOIN collab_summary AS cs
  ON i.institution_id = cs.institution_id
WHERE i.institution_id = @institution_id
```
