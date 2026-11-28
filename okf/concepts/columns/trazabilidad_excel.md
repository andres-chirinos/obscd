---
type: Concept
title: Columnas de Trazabilidad e Invertibilidad Excel
description: Coordenadas físicas base-1 y nombres de archivo/hoja para auditoría biyectiva
  mediante unpivotr.
tags:
- unpivotr
- invertibilidad
- linaje
status: stable
generated:
  by: process:obscd-etl
  at: '2026-11-27T04:27:44Z'
verified:
- by: process:unpivotr-invertibility
  at: '2026-11-27T04:27:44Z'
---

# Columnas de Trazabilidad e Invertibilidad Excel

## Propósito

Cada registro de `obscd_dossier` preserva la dirección exacta de la celda Excel de origen, permitiendo reconstruir la matriz original con `TableFlattener.invert()` y auditar cobertura del 100% mediante `verify_invertibility()`.

## Diccionario de Columnas

| Columna | Tipo | Descripción |
| :--- | :--- | :--- |
| `archivo` | `STRING` | Nombre del archivo `.xlsx` descargado del portal OBSCD. |
| `hoja` | `STRING` | Nombre de la pestaña de cálculo en el libro Excel. |
| `columna_header` | `STRING` | Texto literal del encabezado de columna (ej. `2025(p)`, `Cantidad`). |
| `categoria` / `categoria_padre` / `categoria_hoja` | `STRING` | Valores textuales crudos extraídos por `parse_hierarchy_tree` antes de la normalización semántica. |
| `excel_row` | `INTEGER` | Número de fila física base-1 en Excel. |
| `excel_col` | `INTEGER` | Número de columna física base-1 en Excel. |
