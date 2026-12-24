# Bitácora de cambios — Ciencia Abierta Bolivia

## 2026-12-24

- Migrado el paquete ODKN v0.4 / OKF v0.3 a un bundle 100% autocontenido en `knowledge/` con `base_uri` canónico `https://andres-chirinos.github.io/ciencia/knowledge/` listo para registro en `datos-bo/bundles.yaml`.
- Añadidos espejos Parquet junto a CSV UTF-8 sin BOM / LF dentro de `knowledge/datasets/`, `knowledge/classifications/` y `knowledge/crosswalks/`.
- Reubicados los 8 conectores bibliográficos en `knowledge/services/` y añadidos 4 vocabularios en `knowledge/classifications/`, el crosswalk XKOS `ciencia-departamentos-a-ine-dpa` (con manejo explícito `1:0` para `"Bolivia"`), 8 variables Contract-First en `knowledge/variables/`, 2 reglas normativas en `knowledge/rules/` y la guía `knowledge/skills/run-duckdb.md` (artefactos Tier 2 en `status: draft` para revisión humana).

## 2026-12-13

- Migración inicial desde el formato heredado OKF v0.4.1 (`okf.yaml`) hacia ODKN v0.4 / OKF v0.3 (`index.md`, sidecars `.odkn/access/`, `.odkn/policy/`, `.odkn/drift/`, `.odkn/manifest.json`, `.gitattributes`, `bolivia-annual` y `attesters/sql_equality.py`).

## 2026-11-29

- Publicación inicial del catálogo federado de ciencia abierta de Bolivia con cosecha OpenAlex + arXiv (2010–2026), 25 instituciones bolivianas, 20 países socios y 15 disciplinas científicas.
