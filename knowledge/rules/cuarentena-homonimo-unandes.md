---
type: Rule
title: Regla de cuarentena por homonimia institucional UNANDES (I4210143738)
description: Documenta la exclusión auditable hacia cuarentena del identificador OpenAlex I4210143738
  (Universidad de Los Andes, La Paz) debido a colisión homónima con Universidad de los Andes en Colombia,
  Venezuela y Chile.
tags:
- rule
- data-quality
- disambiguation
- quarantine
- TLP:CLEAR
status: draft
generated:
  by: antigravity/ciencia-odkn-builder-0.2
  at: '2026-12-24T23:30:00Z'
sources:
- id: bolivia-inst-dp-q
  resource: /datasets/bolivia-institutions/datapackage.yaml
  title: Contrato Frictionless de instituciones científicas de Bolivia
- id: bolivia-works-dp-q
  resource: /datasets/bolivia-science-works/datapackage.yaml
  title: Contrato Frictionless de publicaciones científicas de Bolivia
x-odkn:
  labels:
    pref_label:
      es: Cuarentena de homonimia UNANDES (I4210143738)
      en: UNANDES homonym disambiguation quarantine rule
  relations:
  - predicate: skos:related
    path: /datasets/bolivia-institutions.md
  - predicate: skos:related
    path: /datasets/bolivia-science-works.md
  - predicate: skos:related
    path: /concepts/research-institution.md
---

# Regla de cuarentena por homonimia institucional UNANDES (`I4210143738`)

## Hallazgo de auditoría

El algoritmo de desambiguación de afiliaciones de OpenAlex asigna al identificador boliviano `I4210143738` (`Universidad de Los Andes`, La Paz, ROR `https://ror.org/04pqpvr75`) miles de publicaciones pertenecientes en realidad a instituciones homónimas en **Colombia** (Bogotá), **Venezuela** (Mérida) y **Chile** (Santiago).

## Acción normativa (cero descartes silenciosos)

1. **Directorio institucional**[^bolivia-inst-dp-q]: Se retira `I4210143738` de `bolivia_institutions` y se preserva íntegro en `data/processed/quarantine/homonym_unandes_institutions.csv`, re-enumerando las 24 instituciones verificadas restantes (`1`–`24`).
2. **Corpus de publicaciones**[^bolivia-works-dp-q]: Las 12 publicaciones cuya afiliación principal es `"Universidad de Los Andes"` junto a países `CO`, `VE` o `CL` se preservan en `data/processed/quarantine/homonym_unandes_works.csv`, dejando 168 publicaciones verificadas en `bolivia_works`.
3. **Reincorporación futura**: Solo podrá reincorporarse producción de UNANDES Bolivia tras desambiguación explícita por ciudad (`La Paz`, Bolivia) y revisión humana.
