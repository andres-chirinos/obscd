---
type: Concept
title: Vocabulario de Unidades de Medida
description: Definición operativa de conteos absolutos, tasas poblacionales, densidades territoriales y promedios diarios.
tags:
- unidades
- tasas
- qudt
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
x-odkn:
  labels:
    pref_label:
      es: Unidades de Medida OBSCD
      en: OBSCD Units of Measure
    alt_label:
      es:
      - QUDT OBSCD
      - Tasas y Densidades
  relations:
  - predicate: skos:closeMatch
    ref: wd:Q47574
  - predicate: skos:relatedMatch
    ref: qudt:NUM
  - predicate: skos:related
    path: /classifications/dim_unidades.md
---

# Vocabulario de Unidades de Medida

> [!IMPORTANT] Comparabilidad
> Nunca agregue ni compare directamente filas con distinto `unidad_id`. Los cuadros de denuncias absolutas (`numero`) tienen una escala distinta de las tasas (`tasa_100k_hab`, `tasa_100_km2`, `promedio_diario_anual`).

Véase el clasificador tabular en [dim_unidades](../classifications/dim_unidades.md) y la variable [unidad_id](../variables/unidad_id.md).

## Catálogo (8 unidades)

| unidad_id | unidad | unidad_uri | cuadros | obs | descripcion |
| :--- | :--- | :--- | ---: | ---: | :--- |
| km2 | En km2 | http://qudt.org/vocab/unit/KiloM2 | 1 | 10 | Superficie en kilómetros cuadrados por infraestructura policial. |
| numero | En número | http://qudt.org/vocab/unit/NUM | 503 | 52954 | Conteo absoluto de eventos o unidades. |
| porcentaje | En porcentaje | http://qudt.org/vocab/unit/PERCENT | 1 | 161 | Proporción expresada en porcentaje (%). |
| promedio_diario_anual | Por 365 días | https://datosbolivia.org/concept/obscd/unit/promedio_diario_anual | 7 | 497 | Promedio diario anualizado (total anual dividido entre 365 días). |
| tasa_1000_hab | Por 1000 habitantes | https://datosbolivia.org/concept/obscd/unit/tasa_1000_hab | 1 | 10 | Tasa por cada 1.000 habitantes. |
| tasa_1000_km2 | Por 1000 Km2 | https://datosbolivia.org/concept/obscd/unit/tasa_1000_km2 | 5 | 350 | Densidad territorial por cada 1.000 kilómetros cuadrados. |
| tasa_100_km2 | Por 100 Km2 | https://datosbolivia.org/concept/obscd/unit/tasa_100_km2 | 16 | 1123 | Densidad territorial por cada 100 kilómetros cuadrados. |
| tasa_100k_hab | Por 100 mil habitantes | https://datosbolivia.org/concept/obscd/unit/tasa_100k_hab | 22 | 1329 | Tasa por cada 100.000 habitantes. |
