---
type: Table
title: Tabla Dimensional dim_territorios
description: Catálogo maestro normalizado dim_territorios (155 registros únicos).
resource: ../../data/processed/dimensiones/dim_territorios.parquet
tags:
- dimension
- esquema-estrella
- dim_territorios
status: stable
generated:
  by: process:obscd-etl
  at: '2026-11-27T04:27:44Z'
verified:
- by: process:unpivotr-invertibility
  at: '2026-11-27T04:27:44Z'
---

# Tabla Dimensional `dim_territorios`

> [!INFO] Distribución Física
> Disponible en `data/processed/dimensiones/dim_territorios.parquet` y `.csv` (155 filas).

## Esquema

| Columna | Tipo | Descripción |
| :--- | :--- | :--- |
| `territorio_id` | `STRING` | Clave territorial canónica cruzable. |
| `nivel_territorial` | `STRING` | Nivel: pais, departamento, municipio o region_o_depto. |
| `nombre_canonico` | `STRING` | Nombre geográfico normalizado. |
| `codigo_estandar` | `STRING` | Código ISO 3166-2:BO, ISO 3166-1 alpha-3 o INE. |
| `departamento_iso` | `STRING` | Departamento al que pertenece el municipio (ISO 3166-2:BO). |
| `concepto_uri` | `STRING` | URI Wikidata o DatosBolivia. |

## Vocabulario Asociado

* [Consultar taxonomía detallada](../concepts/dimensions/territorio.md)
