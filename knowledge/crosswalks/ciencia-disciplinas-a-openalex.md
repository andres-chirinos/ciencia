---
type: Crosswalk
title: 'Crosswalk: Disciplinas Ciencia Bolivia -> OpenAlex Fields'
description: Correspondencia XKOS determinista de 27 entradas (26 campos científicos 1:1 y 1 entrada 1:0
  para obras sin clasificación disciplinar) hacia identificadores de campo de OpenAlex.
resource: /crosswalks/ciencia-disciplinas-a-openalex/ciencia_disciplinas_a_openalex.csv
tags:
- crosswalk
- xkos
- openalex
- disciplines
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: dp-cw-openalex-disc
  resource: /crosswalks/ciencia-disciplinas-a-openalex/datapackage.yaml
  title: Contrato Frictionless del crosswalk disciplinas a OpenAlex
x-odkn:
  labels:
    pref_label:
      es: Correspondencia Disciplinas -> OpenAlex
      en: Bolivia scientific disciplines to OpenAlex fields crosswalk
  metadata:
  - standard: datapackage/2.0
    path: /crosswalks/ciencia-disciplinas-a-openalex/datapackage.yaml
    sha256: a6bc8d669f9bebceaf3bfd70b7e93b9ae8f007647bc463234ef77aeafffd0bff
    license: CC-BY-4.0
    publisher:
      name: Ciencia Abierta Bolivia
  contracts:
  - standard: tableschema/datapackage
    path: /crosswalks/ciencia-disciplinas-a-openalex/datapackage.yaml
    sha256: a6bc8d669f9bebceaf3bfd70b7e93b9ae8f007647bc463234ef77aeafffd0bff
    format: yaml
  distributions:
  - path: /crosswalks/ciencia-disciplinas-a-openalex/ciencia_disciplinas_a_openalex.csv
    sha256: 28457321820ccf14551c6cfe8d196df80c175a39a89f97e96ccf89c15974577e
    media_type: text/csv
    format: csv
    byte_size: 1465
  - path: /crosswalks/ciencia-disciplinas-a-openalex/ciencia_disciplinas_a_openalex.parquet
    sha256: ae9cfe6b363e0d644439809615bc12d5154a7303e7998570fd95076eaadaf90a
    media_type: application/vnd.apache.parquet
    format: parquet
    byte_size: 4244
  lineage:
  - relation: prov:used
    path: /classifications/scientific-fields.md
  - relation: prov:used
    path: /datasets/bolivia-topics.md
  - relation: prov:used
    path: /datasets/bolivia-dept-disciplines.md
  - relation: prov:used
    path: /datasets/bolivia-inst-disciplines.md
  - relation: prov:used
    path: /datasets/bolivia-science-works.md
  relations:
  - predicate: dct:conformsTo
    ref: openalex:fields
  - predicate: skos:related
    path: /variables/scientific-field.md
  - predicate: skos:related
    path: /rules/clasificacion-disciplinar-abierta.md
---

# Crosswalk: Disciplinas Ciencia Bolivia -> OpenAlex Fields

Formaliza la correspondencia auditable[^dp-cw-openalex-disc] de **27 entradas** entre los códigos disciplinares del observatorio y la taxonomía abierta de campos científicos de OpenAlex:

- **26 entradas `1:1`**: los 26 campos científicos oficiales (`11` a `36`) definidos en [scientific-fields](../classifications/scientific-fields.md) mapeados hacia `https://openalex.org/fields/<codigo>`.
- **1 entrada `1:0` (`Unclassified`)**: obras aún sin asignación disciplinar en OpenAlex, respaldada normativamente por [clasificacion-disciplinar-abierta](../rules/clasificacion-disciplinar-abierta.md).
