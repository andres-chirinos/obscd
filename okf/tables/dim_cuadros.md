---
type: Table
title: Tabla Dimensional dim_cuadros
description: Catálogo maestro normalizado dim_cuadros (556 registros únicos).
resource: ../../data/processed/dimensiones/dim_cuadros.parquet
tags:
- dimension
- esquema-estrella
- dim_cuadros
status: stable
generated:
  by: process:obscd-etl
  at: '2026-11-27T04:27:44Z'
verified:
- by: process:unpivotr-invertibility
  at: '2026-11-27T04:27:44Z'
---

# Tabla Dimensional `dim_cuadros`

> [!INFO] Distribución Física
> Disponible en `data/processed/dimensiones/dim_cuadros.parquet` y `.csv` (556 filas).

## Esquema

| Columna | Tipo | Descripción |
| :--- | :--- | :--- |
| `cuadro` | `STRING` | Código único del cuadro OBSCD. |
| `apartado` | `STRING` | Apartado temático principal. |
| `apartado_id` | `STRING` | Slug del apartado. |
| `subapartado` | `STRING` | Subapartado departamental. |
| `ambito` | `STRING` | Ámbito geográfico textual. |
| `ambito_id` | `STRING` | Ámbito geográfico normalizado. |
| `ambito_iso` | `STRING` | Código ISO 3166-2:BO / BO / ALC. |
| `dimension` | `STRING` | Dimensión cruda. |
| `dimension_id` | `STRING` | Dimensión normalizada. |
| `sujeto_estadistico` | `STRING` | Sujeto estadístico medido. |
| `unidad` | `STRING` | Unidad de medida textual. |
| `unidad_id` | `STRING` | Identificador de unidad. |
| `titulo` | `STRING` | Título del cuadro. |
| `fuente` | `STRING` | Fuente estadística primaria. |
| `elaboracion` | `STRING` | Responsable de elaboración. |
| `archivo` | `STRING` | Archivo Excel origen. |
| `hoja` | `STRING` | Hoja Excel origen. |
| `observaciones` | `INTEGER` | Número de observaciones extraídas. |
| `anio_min` | `INTEGER` | Primer año cubierto. |
| `anio_max` | `INTEGER` | Último año cubierto. |
| `tiene_preliminar` | `BOOLEAN` | Contiene cifras preliminares (p). |
| `notas` | `STRING` | Notas metodológicas al pie del cuadro. |
| `url_fuente` | `STRING` | URL oficial de descarga. |

## Vocabulario Asociado

* [Consultar taxonomía detallada](../concepts/columns/contexto_institucional.md)
