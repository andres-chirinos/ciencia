---
okf_version: '0.3'
title: Ciencia Abierta Bolivia — Paquete de Conocimiento ODKN
description: Paquete autocontenido ODKN v0.4 / OKF v0.3 de producción científica boliviana con 10 datasets
  tabulares, 8 servicios bibliográficos OpenAPI, 7 clasificaciones controladas, 3 crosswalks XKOS (INE-DPA,
  ROR, OpenAlex), 14 variables DRY, 7 reglas normativas y 7 cómputos atestiguados en DuckDB.
license: CC-BY-4.0
x-odkn:
  base_uri: https://andres-chirinos.github.io/ciencia/knowledge/
  tlp_ceiling: TLP:CLEAR
  trust_policy: gradual
  type_map:
    Classification: data
    Crosswalk: data
  prefixes:
    ciencia: https://andres-chirinos.github.io/ciencia/knowledge/
    ine-dpa: https://datos.bo/bundles/ine-dpa/
    dct: http://purl.org/dc/terms/
    dcat: http://www.w3.org/ns/dcat#
    skos: http://www.w3.org/2004/02/skos/core#
    prov: http://www.w3.org/ns/prov#
    qudt: http://qudt.org/vocab/unit/
    schema: https://schema.org/
    wd: https://www.wikidata.org/wiki/
    ror: https://ror.org/
    orcid: https://orcid.org/
    doi: https://doi.org/
    openalex: https://openalex.org/
    scielo: https://scielo.org/
---

# Ciencia Abierta Bolivia — Paquete de Conocimiento ODKN

Paquete reproducible y autocontenido conforme a **OKF v0.3** y **ODKN v0.4** para analítica bibliométrica de Bolivia, diseñado para interoperar offline con el DataMesh boliviano (`datos-bo/ine-dpa`), ROR, ORCID, SciELO Bolivia y OpenAlex.

## Navegación del paquete

- [Conceptos de dominio (`concepts/`, 4)](./concepts/index.md)
- [Conjuntos de datos (`datasets/`, 10)](./datasets/index.md)
- [Servicios bibliográficos (`services/`, 8)](./services/index.md)
- [Clasificaciones controladas (`classifications/`, 7)](./classifications/index.md)
- [Correspondencias XKOS (`crosswalks/`, 3)](./crosswalks/index.md)
- [Variables Contract-First (`variables/`, 14)](./variables/index.md)
- [Reglas de calidad y gobernanza (`rules/`, 7)](./rules/index.md)
- [Cómputos atestiguados (`computations/`, 7)](./computations/index.md)
- [Métricas del observatorio (`metrics/`, 1)](./metrics/index.md)
- [Guías de ejecución (`skills/`, 1)](./skills/index.md)
- [Atestiguadores deterministas (`attesters/`, 1)](./attesters/index.md)
- [Bitácora de cambios (`log.md`)](./log.md)
