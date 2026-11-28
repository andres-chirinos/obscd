---
type: Table
title: Tabla Dimensional dim_tiempo
description: Catálogo maestro normalizado dim_tiempo (52 registros únicos).
resource: ../../data/processed/dimensiones/dim_tiempo.parquet
tags:
- dimension
- esquema-estrella
- dim_tiempo
status: stable
generated:
  by: process:obscd-etl
  at: '2026-11-27T04:27:44Z'
verified:
- by: process:unpivotr-invertibility
  at: '2026-11-27T04:27:44Z'
---

# Tabla Dimensional `dim_tiempo`

> [!INFO] Distribución Física
> Disponible en `data/processed/dimensiones/dim_tiempo.parquet` y `.csv` (52 filas).

## Esquema

| Columna | Tipo | Descripción |
| :--- | :--- | :--- |
| `tiempo_concepto_id` | `STRING` | Clave canónica temporal (MES:01, DIA:1_LUN\|FRANJA:00_05). |
| `tipo_tiempo` | `STRING` | Granularidad: mes o dia_y_hora. |
| `nombre_canonico` | `STRING` | Etiqueta temporal normalizada. |
| `codigo_estandar` | `STRING` | Código numérico ISO de mes (01-12) o día (1-7). |
| `concepto_uri` | `STRING` | URI del concepto temporal. |
| `observaciones` | `INTEGER` | Cantidad total de observaciones. |

## Vocabulario Asociado

* [Consultar taxonomía detallada](../concepts/dimensions/tiempo.md)
