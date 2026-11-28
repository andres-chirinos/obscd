---
type: Concept
title: Columnas de Medidas, Unidades y Agregación
description: Semántica de la variable cuantitativa `valor`, el indicador `es_total`,
  `preliminar` y las unidades normalizadas.
tags:
- medidas
- unidades
- anti-doble-conteo
status: stable
generated:
  by: process:obscd-etl
  at: '2026-11-27T04:27:44Z'
verified:
- by: process:unpivotr-invertibility
  at: '2026-11-27T04:27:44Z'
---

# Columnas de Medidas, Unidades y Agregación

> [!WARNING] Regla Anti-Doble-Conteo
> Siempre filtre `WHERE es_total = FALSE` antes de sumar `valor` con `SUM(valor)`. Los cuadros del OBSCD incluyen filas agregadas (`TOTAL`, `Total`, `NACIONAL`) junto a sus componentes.

## Diccionario de Columnas

| Columna | Tipo | Descripción |
| :--- | :--- | :--- |
| `valor` | `NUMBER` | Magnitud observada en la celda Excel original. |
| `unidad` | `STRING` | Unidad textual original declarada en la fila 4 del cuadro (ej. `En número`). |
| `unidad_id` | `STRING` | Clave normalizada de unidad (`numero`, `tasa_100k_hab`, `tasa_100_km2`, `promedio_diario_anual`, etc.). |
| `unidad_uri` | `URI` | URI QUDT o DatosBolivia de la unidad de medida. |
| `es_total` | `BOOLEAN` | `TRUE` cuando la fila representa un total agregado o subtotal nacional (`TOTAL`, `Total`, `NACIONAL`). |
| `nivel` | `INTEGER` | Nivel jerárquico de la fila: `0` raíz o padre, `1` subcategoría indentada en Excel. |
| `preliminar` | `BOOLEAN` | `TRUE` cuando la columna original lleva marcador `(p)` (ej. `2025(p)`). |

## Regla de Jerarquías con Subtotales (`nivel`)

En cuadros bivariados con filas padre numéricas (ej. `3.1.2.2`: `Hombres` en `nivel=0` y grupos de edad en `nivel=1`), filtre **un solo nivel** (`nivel = 1` o `nivel = 0`) además de `es_total = FALSE` para no sumar padres e hijos simultáneamente.
