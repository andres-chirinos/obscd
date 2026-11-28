---
type: Table
title: Tabla Dimensional dim_unidades
description: Catálogo maestro normalizado dim_unidades (8 registros únicos).
resource: ../../data/processed/dimensiones/dim_unidades.parquet
tags:
- dimension
- esquema-estrella
- dim_unidades
status: stable
generated:
  by: process:obscd-etl
  at: '2026-11-27T04:27:44Z'
verified:
- by: process:unpivotr-invertibility
  at: '2026-11-27T04:27:44Z'
---

# Tabla Dimensional `dim_unidades`

> [!INFO] Distribución Física
> Disponible en `data/processed/dimensiones/dim_unidades.parquet` y `.csv` (8 filas).

## Esquema

| Columna | Tipo | Descripción |
| :--- | :--- | :--- |
| `unidad_id` | `STRING` | Clave canónica de la unidad de medida. |
| `unidad` | `STRING` | Texto de unidad en cuadros OBSCD. |
| `unidad_uri` | `STRING` | URI QUDT o DatosBolivia. |
| `cuadros` | `INTEGER` | Cantidad de cuadros que usan la unidad. |
| `observaciones` | `INTEGER` | Cantidad de observaciones. |
| `descripcion` | `STRING` | Definición operativa de la unidad. |

## Vocabulario Asociado

* [Consultar taxonomía detallada](../concepts/dimensions/unidades_medida.md)
