---
type: Concept
title: Vocabulario de Unidades de Medida
description: Definición operativa de conteos absolutos, tasas poblacionales, densidades
  territoriales y promedios diarios.
tags:
- unidades
- tasas
- qudt
status: stable
generated:
  by: process:obscd-etl
  at: '2026-11-27T04:27:44Z'
verified:
- by: process:unpivotr-invertibility
  at: '2026-11-27T04:27:44Z'
skos:
- http://www.wikidata.org/entity/Q47574
---

# Vocabulario de Unidades de Medida

> [!IMPORTANT] Comparabilidad
> Nunca agregue ni compare directamente filas con distinto `unidad_id`. Los cuadros de denuncias absolutas (`numero`) tienen una escala distinta de las tasas (`tasa_100k_hab`, `tasa_100_km2`, `promedio_diario_anual`).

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
