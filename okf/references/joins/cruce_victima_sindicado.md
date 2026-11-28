---
type: Reference
title: Cruce Víctima vs Sindicado
description: Patrón SQL para contrastar perfiles demográficos, etarios y de temperancia
  entre víctimas y sindicados usando sujeto_estadistico.
tags:
- join
- sql
- cruce
- duckdb
status: stable
generated:
  by: process:obscd-etl
  at: '2026-11-27T04:27:44Z'
verified:
- by: process:unpivotr-invertibility
  at: '2026-11-27T04:27:44Z'
---

# Cruce Víctima vs Sindicado

## Propósito

Contrasta la distribución por sexo, grupo de edad o temperancia de víctimas frente a sindicados en un mismo delito y ámbito territorial mediante `sujeto_estadistico` y el diccionario [demografía](../../concepts/dimensions/demografia.md).

## Consulta SQL (DuckDB)

```sql
WITH vic AS (
  SELECT ambito_iso, anio, categoria_concepto_id, categoria_normalizada, valor AS victimas
  FROM 'data/processed/obscd_dossier.parquet'
  WHERE cuadro = '3.1.2.2' AND NOT es_total AND nivel = 1
),
sin AS (
  SELECT ambito_iso, anio, categoria_concepto_id, valor AS sindicados
  FROM 'data/processed/obscd_dossier.parquet'
  WHERE cuadro = '3.1.2.6' AND NOT es_total AND nivel = 1
)
SELECT
  vic.anio,
  vic.categoria_normalizada AS sexo_y_edad,
  vic.victimas,
  sin.sindicados
FROM vic
JOIN sin USING (ambito_iso, anio, categoria_concepto_id)
ORDER BY vic.anio, vic.categoria_normalizada;
```
