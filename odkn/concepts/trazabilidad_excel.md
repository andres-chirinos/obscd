---
type: Concept
title: Columnas de Trazabilidad e Invertibilidad Excel
description: Coordenadas físicas base-1 y nombres de archivo/hoja para auditoría biyectiva mediante unpivotr.
tags:
- unpivotr
- invertibilidad
- linaje
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
x-odkn:
  labels:
    pref_label:
      es: Trazabilidad e Invertibilidad Excel
      en: Excel Traceability and Invertibility
    alt_label:
      es:
      - Auditoría unpivotr
      - Coordenadas de Celda Excel
  relations:
  - predicate: skos:related
    path: /variables/excel_row.md
---

# Columnas de Trazabilidad e Invertibilidad Excel

## Propósito

Cada registro de [obscd_dossier](../datasets/obscd_dossier.md) preserva la dirección exacta de la celda Excel de origen, permitiendo reconstruir la matriz original con `TableFlattener.invert()` y auditar cobertura del 100% mediante `verify_invertibility()`.

## Campos de Auditoría

- `archivo`: Nombre del archivo `.xlsx` descargado del portal OBSCD.
- `hoja`: Nombre de la pestaña de cálculo en el libro Excel.
- `columna_header`: Texto literal del encabezado de columna (ej. `2025(p)`, `Cantidad`).
- `categoria`, `categoria_padre` y `categoria_hoja`: Valores textuales crudos extraídos por `parse_hierarchy_tree` antes de la normalización semántica.
- [`excel_row`](../variables/excel_row.md) y `excel_col`: Coordenadas físicas base-1 de fila y columna en Excel.
