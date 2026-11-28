---
type: Table
title: Tabla Dimensional dim_delitos
description: Catálogo maestro normalizado dim_delitos (103 registros únicos).
resource: ../../data/processed/dimensiones/dim_delitos.parquet
tags:
- dimension
- esquema-estrella
- dim_delitos
status: stable
generated:
  by: process:obscd-etl
  at: '2026-11-27T04:27:44Z'
verified:
- by: process:unpivotr-invertibility
  at: '2026-11-27T04:27:44Z'
---

# Tabla Dimensional `dim_delitos`

> [!INFO] Distribución Física
> Disponible en `data/processed/dimensiones/dim_delitos.parquet` y `.csv` (103 filas).

## Esquema

| Columna | Tipo | Descripción |
| :--- | :--- | :--- |
| `delito_concepto_id` | `STRING` | Clave canónica del delito o grupo de delitos. |
| `tipo_taxonomia` | `STRING` | Nivel taxonómico: delito, grupo_delitos o tipo_violencia. |
| `nombre_canonico` | `STRING` | Nombre normalizado del tipo delictivo. |
| `concepto_uri` | `STRING` | URI Wikidata o DatosBolivia. |
| `cuadros` | `INTEGER` | Cantidad de cuadros donde aparece. |
| `observaciones` | `INTEGER` | Cantidad total de observaciones. |
| `variantes_crudas` | `STRING` | Variantes ortográficas crudas unificadas. |

## Vocabulario Asociado

* [Consultar taxonomía detallada](../concepts/dimensions/delito.md)
