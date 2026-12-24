---
okf_version: '0.3'
title: Ciencia Abierta Bolivia — Paquete de Conocimiento ODKN
description: Paquete autocontenido ODKN v0.4 / OKF v0.3 de producción científica boliviana con datasets
  tabulares, servicios bibliográficos OpenAPI, clasificaciones controladas, crosswalk XKOS hacia INE-DPA,
  variables DRY y cómputos atestiguados en DuckDB.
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
---

# Ciencia Abierta Bolivia — Paquete de Conocimiento ODKN

Paquete reproducible y autocontenido conforme a **OKF v0.3** y **ODKN v0.4** para analítica bibliométrica de Bolivia, diseñado para interoperar offline con el DataMesh boliviano (`datos-bo/ine-dpa`).

## Navegación del paquete

- [Conceptos de dominio (`concepts/`, 4)](./concepts/index.md)
- [Conjuntos de datos (`datasets/`, 5)](./datasets/index.md)
- [Servicios bibliográficos (`services/`, 8)](./services/index.md)
- [Clasificaciones controladas (`classifications/`, 4)](./classifications/index.md)
- [Correspondencias XKOS (`crosswalks/`, 1)](./crosswalks/index.md)
- [Variables Contract-First (`variables/`, 8)](./variables/index.md)
- [Reglas de calidad y gobernanza (`rules/`, 2)](./rules/index.md)
- [Cómputos atestiguados (`computations/`, 3)](./computations/index.md)
- [Métricas del observatorio (`metrics/`, 1)](./metrics/index.md)
- [Guías de ejecución (`skills/`, 1)](./skills/index.md)
- [Atestiguadores deterministas (`attesters/`, 1)](./attesters/index.md)
- [Bitácora de cambios (`log.md`)](./log.md)
