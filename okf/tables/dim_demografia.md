---
type: Table
title: Tabla Dimensional dim_demografia
description: Catálogo maestro normalizado dim_demografia (50 registros únicos).
resource: ../../data/processed/dimensiones/dim_demografia.parquet
tags:
- dimension
- esquema-estrella
- dim_demografia
status: stable
generated:
  by: process:obscd-etl
  at: '2026-11-27T04:27:44Z'
verified:
- by: process:unpivotr-invertibility
  at: '2026-11-27T04:27:44Z'
---

# Tabla Dimensional `dim_demografia`

> [!INFO] Distribución Física
> Disponible en `data/processed/dimensiones/dim_demografia.parquet` y `.csv` (50 filas).

## Esquema

| Columna | Tipo | Descripción |
| :--- | :--- | :--- |
| `demografia_concepto_id` | `STRING` | Clave canónica demográfica o conductual. |
| `dimension_id` | `STRING` | Dimensión origen (sexo, sexo_y_grupo_edad, temperancia, relacion_agresor). |
| `nombre_canonico` | `STRING` | Etiqueta jerárquica normalizada. |
| `categoria_hoja` | `STRING` | Etiqueta hoja normalizada. |
| `codigo_estandar` | `STRING` | Código estándar (M/F/U cuando aplica). |
| `concepto_uri` | `STRING` | URI Wikidata o DatosBolivia. |
| `observaciones` | `INTEGER` | Cantidad total de observaciones. |

## Vocabulario Asociado

* [Consultar taxonomía detallada](../concepts/dimensions/demografia.md)
