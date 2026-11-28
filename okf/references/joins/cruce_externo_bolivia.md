---
type: Reference
title: Cruce con Fuentes Externas de Bolivia (INE / Censo / UNODC)
description: Guía de interoperabilidad para enlazar datos OBSCD con proyecciones del
  INE, Censo 2024 o catálogos externos mediante códigos estándar.
tags:
- join
- sql
- cruce
- duckdb
status: stable
generated:
  by: process:obscd-etl
  at: '2026-11-27T04:27:44Z'
verified:
- by: process:unpivotr-invertibility
  at: '2026-11-27T04:27:44Z'
---

# Cruce con Fuentes Externas de Bolivia

## Claves de Interoperabilidad Externa

1. **Departamentos de Bolivia:** Utilice `ambito_iso` (`BO-H`..`BO-N`) o `ambito_ine_depto` (`01`..`09`), estándar utilizado por el INE y los bundles de DatosBolivia (ver [territorio](../../concepts/dimensions/territorio.md)).
2. **Países de América Latina:** Utilice `categoria_codigo_estandar` (ISO 3166-1 alpha-3: `BOL`, `ARG`, `BRA`, `CHL`, etc.) o `categoria_concepto_uri` (Wikidata `http://www.wikidata.org/entity/Q...`).
3. **Dimensión Sexo:** Utilice `categoria_codigo_estandar` (`M`, `F`, `U`) para empatar con tabulados censales y encuestas de hogares.
