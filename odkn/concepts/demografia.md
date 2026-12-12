---
type: Concept
title: Taxonomía Demográfica y Conductual
description: Vocabulario armonizado para sexo, grupos de edad, estado de temperancia y relación víctima-agresor.
tags:
- demografia
- sexo
- edad
- temperancia
- victima
- sindicado
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
x-odkn:
  labels:
    pref_label:
      es: Taxonomía Demográfica OBSCD
      en: OBSCD Demographic Taxonomy
    alt_label:
      es:
      - ISO 5218 Sexo
      - Grupos Etarios OBSCD
      - Temperancia
  relations:
  - predicate: skos:closeMatch
    ref: wd:Q37732
  - predicate: skos:broader
    path: /concepts/seguridad_ciudadana.md
  - predicate: skos:related
    path: /classifications/dim_demografia.md
---

# Taxonomía Demográfica y Conductual

## Reglas de Armonización

- **Sexo (ISO 5218 / SDMX):** `Hombres` -> `SEXO:M` (`M`), `Mujeres` -> `SEXO:F` (`F`), `Indeterminado` -> `SEXO:U` (`U`).
- **Grupos de edad:** `Menos de 18` y `0 - 17` se unifican bajo `EDAD:00_17`.
- **Temperancia:** `Sobriedad` y `Sobrio` se unifican en `TEMP:SOBRIO`.
- **Cruce Víctima vs Sindicado:** Combine `categoria_concepto_id` con `sujeto_estadistico IN ('victima', 'sindicado')`. Véase [sujeto_estadistico](../variables/sujeto_estadistico.md) y [dim_demografia](../classifications/dim_demografia.md).

## Catálogo Completo (50 conceptos)

| demografia_concepto_id | dimension_id | nombre_canonico | codigo_estandar | obs |
| :--- | :--- | :--- | :--- | ---: |
| EDAD:00_17 | sexo_y_grupo_edad | 0 - 17 |  | 7 |
| EDAD:18_29 | sexo_y_grupo_edad | 18 - 29 |  | 7 |
| EDAD:30_39 | sexo_y_grupo_edad | 30 - 39 |  | 7 |
| EDAD:40_49 | sexo_y_grupo_edad | 40 - 49 |  | 7 |
| EDAD:50_59 | sexo_y_grupo_edad | 50 - 59 |  | 7 |
| EDAD:60_69 | sexo_y_grupo_edad | 60 - 69 |  | 7 |
| EDAD:70_MAS | sexo_y_grupo_edad | 70 o más |  | 7 |
| REL:CONCUBINAO | relacion_agresor | Concubina(o) |  | 70 |
| REL:CONYUGE | relacion_agresor | Cónyuge |  | 70 |
| REL:EX_CONYUGE | relacion_agresor | Ex cónyuge |  | 70 |
| REL:EX_PAREJA | relacion_agresor | Ex pareja |  | 70 |
| REL:INDETERMINADO | relacion_agresor | Indeterminado |  | 70 |
| REL:NINGUNA | relacion_agresor | Ninguna |  | 70 |
| REL:OTROS | relacion_agresor | Otros |  | 70 |
| REL:OTROS_FAMILIARES | relacion_agresor | Otros familiares |  | 70 |
| REL:PAREJA | relacion_agresor | Pareja |  | 70 |
| REL:PARENTESCO_POR_AFINIDAD | relacion_agresor | Parentesco por afinidad |  | 70 |
| SEXO:F | sexo | Mujeres | F | 770 |
| SEXO:F\|EDAD:00_17 | sexo_y_grupo_edad | Mujeres > 0 - 17 | F | 665 |
| SEXO:F\|EDAD:18_29 | sexo_y_grupo_edad | Mujeres > 18 - 29 | F | 707 |
| SEXO:F\|EDAD:30_39 | sexo_y_grupo_edad | Mujeres > 30 - 39 | F | 707 |
| SEXO:F\|EDAD:40_49 | sexo_y_grupo_edad | Mujeres > 40 - 49 | F | 707 |
| SEXO:F\|EDAD:50_59 | sexo_y_grupo_edad | Mujeres > 50 - 59 | F | 672 |
| SEXO:F\|EDAD:60_69 | sexo_y_grupo_edad | Mujeres > 60 - 69 | F | 630 |
| SEXO:F\|EDAD:70_MAS | sexo_y_grupo_edad | Mujeres > 70 o más | F | 553 |
| SEXO:F\|EDAD:INDETERMINADO | sexo_y_grupo_edad | Mujeres > Indeterminado | F | 700 |
| SEXO:M | sexo | Hombres | M | 763 |
| SEXO:M\|EDAD:00_17 | sexo_y_grupo_edad | Hombres > 0 - 17 | M | 686 |
| SEXO:M\|EDAD:18_29 | sexo_y_grupo_edad | Hombres > 18 - 29 | M | 679 |
| SEXO:M\|EDAD:30_39 | sexo_y_grupo_edad | Hombres > 30 - 39 | M | 693 |
| SEXO:M\|EDAD:40_49 | sexo_y_grupo_edad | Hombres > 40 - 49 | M | 672 |
| SEXO:M\|EDAD:50_59 | sexo_y_grupo_edad | Hombres > 50 - 59 | M | 693 |
| SEXO:M\|EDAD:60_69 | sexo_y_grupo_edad | Hombres > 60 - 69 | M | 602 |
| SEXO:M\|EDAD:70_MAS | sexo_y_grupo_edad | Hombres > 70 o más | M | 567 |
| SEXO:M\|EDAD:INDETERMINADO | sexo_y_grupo_edad | Hombres > Indeterminado | M | 672 |
| SEXO:U | sexo | Indeterminado | U | 770 |
| SEXO:U\|EDAD:00_17 | sexo_y_grupo_edad | Indeterminado > 0 - 17 | U | 217 |
| SEXO:U\|EDAD:18_29 | sexo_y_grupo_edad | Indeterminado > 18 - 29 | U | 196 |
| SEXO:U\|EDAD:30_39 | sexo_y_grupo_edad | Indeterminado > 30 - 39 | U | 210 |
| SEXO:U\|EDAD:40_49 | sexo_y_grupo_edad | Indeterminado > 40 - 49 | U | 154 |
| SEXO:U\|EDAD:50_59 | sexo_y_grupo_edad | Indeterminado > 50 - 59 | U | 77 |
| SEXO:U\|EDAD:60_69 | sexo_y_grupo_edad | Indeterminado > 60 - 69 | U | 56 |
| SEXO:U\|EDAD:70_MAS | sexo_y_grupo_edad | Indeterminado > 70 o más | U | 14 |
| SEXO:U\|EDAD:INDETERMINADO | sexo_y_grupo_edad | Indeterminado > Indeterminado | U | 427 |
| TEMP:BAJO_EFECTO_DROGAS | temperancia | Bajo efecto de drogas |  | 84 |
| TEMP:ESTADO_EBRIEDAD | temperancia | Estado de ebriedad |  | 294 |
| TEMP:HALITO_ALCOHOLICO | temperancia | Hálito alcohólico |  | 266 |
| TEMP:INDETERMINADO | temperancia | Indeterminado |  | 294 |
| TEMP:SOBRIO | temperancia | Sobrio |  | 294 |
| TEMP:SUSTANCIAS_QUIMICAS_DESCONOCIDAS | temperancia | Sustancias químicas desconocidas |  | 56 |
