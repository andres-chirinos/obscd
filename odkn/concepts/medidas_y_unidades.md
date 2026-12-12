---
type: Concept
title: Columnas de Medidas, Unidades y Agregación
description: Semántica de la variable cuantitativa valor, el indicador es_total, nivel, preliminar y las unidades normalizadas.
tags:
- medidas
- unidades
- anti-doble-conteo
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
x-odkn:
  labels:
    pref_label:
      es: Medidas, Unidades y Agregación
      en: Measures, Units and Aggregation
    alt_label:
      es:
      - Semántica de valor y es_total
      - Regla de nivel jerárquico
  relations:
  - predicate: skos:related
    path: /variables/valor.md
  - predicate: skos:related
    path: /variables/es_total.md
  - predicate: skos:related
    path: /variables/nivel.md
  - predicate: skos:related
    path: /rules/no_doble_conteo.md
---

# Columnas de Medidas, Unidades y Agregación

> [!WARNING] Regla Anti-Doble-Conteo
> Siempre filtre `WHERE es_total = FALSE` antes de sumar `valor` con `SUM(valor)`. Los cuadros del OBSCD incluyen filas agregadas (`TOTAL`, `Total`, `NACIONAL`) junto a sus componentes. Véase [No Doble Conteo](../rules/no_doble_conteo.md).

## Semántica de Variables

- [`valor`](../variables/valor.md): Magnitud observada en la celda Excel original.
- `unidad`, [`unidad_id`](../variables/unidad_id.md) y `unidad_uri`: Unidad textual original, identificador normalizado (`numero`, `tasa_100k_hab`, `tasa_100_km2`, `promedio_diario_anual`, etc.) y URI QUDT/DatosBolivia.
- [`es_total`](../variables/es_total.md): `TRUE` cuando la fila representa un total agregado o subtotal nacional (`TOTAL`, `Total`, `NACIONAL`).
- [`nivel`](../variables/nivel.md): Nivel jerárquico de la fila: `0` raíz o padre, `1` subcategoría indentada en Excel.
- [`preliminar`](../variables/preliminar.md): `TRUE` cuando la columna original lleva marcador `(p)` (ej. `2025(p)`).

## Regla de Jerarquías con Subtotales (`nivel`)

En cuadros bivariados con filas padre numéricas (ej. `3.1.2.2`: `Hombres` en `nivel=0` y grupos de edad en `nivel=1`), filtre **un solo nivel** (`nivel = 1` o `nivel = 0`) además de `es_total = FALSE` para no sumar padres e hijos simultáneamente.
