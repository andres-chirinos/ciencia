---
type: Rule
title: Regla de cuarentena de homónimos institucionales y falsos positivos de arXiv
description: Gobierna el aislamiento auditable de 8 instituciones homónimas en OpenAlex BO, 16 obras homónimas
  y 8 falsos positivos de arXiv del autor Bolivia Cuevas-Otahola, garantizando cero descartes silenciosos.
tags:
- rule
- data-quality
- disambiguation
- quarantine
- ror
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.3
  at: '2026-12-25T01:45:00Z'
sources:
- id: audit-dp
  resource: /datasets/bolivia-institution-audit/datapackage.yaml
  title: Contrato Frictionless de auditoría forense institucional
- id: cw-ror-dp
  resource: /crosswalks/ciencia-instituciones-a-ror/datapackage.yaml
  title: Contrato Frictionless del crosswalk instituciones a ROR
- id: works-dp-hom
  resource: /datasets/bolivia-science-works/datapackage.yaml
  title: Contrato Frictionless de publicaciones científicas de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Cuarentena de homónimos institucionales y falsos positivos
      en: Institutional homonyms and arXiv false-positive quarantine rule
  relations:
  - predicate: skos:related
    path: /rules/cuarentena-homonimo-unandes.md
  - predicate: skos:related
    path: /datasets/bolivia-institution-audit.md
  - predicate: skos:related
    path: /datasets/bolivia-institutions.md
  - predicate: skos:related
    path: /crosswalks/ciencia-instituciones-a-ror.md
---

# Regla de cuarentena de homónimos institucionales y falsos positivos de arXiv

## Alcance

Esta regla generaliza [cuarentena-homonimo-unandes](./cuarentena-homonimo-unandes.md) y respalda las 8 entradas `1:0` por homonimia en [ciencia-instituciones-a-ror](../crosswalks/ciencia-instituciones-a-ror.md)[^cw-ror-dp], documentadas íntegramente en el dataset [bolivia-institution-audit](../datasets/bolivia-institution-audit.md)[^audit-dp].

## Homónimos institucionales en cuarentena (8 entidades)

Mediante muestreo de cadenas crudas de afiliación en OpenAlex se aislaron 8 identificadores `BO` con alta contaminación extranjera en `data/processed/quarantine/homonym_institutions.csv`:

- `I120753068` — Universidad La Salle Bolivia (precisión muestral `20.8%`; colisión con `CO;MX;PH`, 5,545 obras crudas).
- `I4210143738` — Universidad de Los Andes Bolivia / UNANDES (precisión `0.0%`; `CO;CL;VE`, 4,105 obras crudas).
- `I4210146931` — Universidad Andina Simón Bolívar / UASB (precisión `0.0%`; `EC;BR`, 3,148 obras crudas).
- `I4210107451` — Universidad Loyola (precisión `13.3%`; `ES;CO`, 205 obras crudas).
- `I4210108197` — Universidad Central / UNICEN (precisión `13.3%`; `AR;CO;CU;CL`, 168 obras crudas).
- `I4210149083` — Universidad Unidad (precisión `0.0%`; `ES;AR;CO;IL`, 52 obras crudas).
- `I4210133381` — Universidad Latinoamericana / ULAT (precisión `20.0%`; `MX;PE`, 42 obras crudas).
- `I4210123397` — Plan International Bolivia (precisión `6.7%`; `GB;US;AU;KE;CO;TZ;UG`, 36 obras crudas).

## Obras en cuarentena (24 registros auditables)

1. **Obras homónimas institucionales (16)**: 12 registros de UNANDES y 4 registros de UASB Ecuador (`W4400620765`, `W1541057556`, `W7236861384`, `W7236814513`) preservados en `data/processed/quarantine/homonym_works.csv`.
2. **Falsos positivos de arXiv (8)**: 8 preimpresiones capturadas por `all:Bolivia` pertenecientes a la investigadora `Bolivia Cuevas-Otahola` sin afiliación boliviana, aisladas en `data/processed/quarantine/false_positive_arxiv_works.csv` antes de conformar las 505 publicaciones verificadas de `bolivia_works`[^works-dp-hom].
