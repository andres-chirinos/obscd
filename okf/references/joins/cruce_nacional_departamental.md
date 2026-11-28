---
type: Reference
title: Cruce Nacional vs Departamental y Municipal
description: Patrón SQL para cruzar denuncias en ciudades capitales (cuadros nacionales)
  con cuadros municipales departamentales.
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

# Cruce Nacional vs Departamental y Municipal

## Propósito

Permite comparar los registros de capitales de departamento y El Alto (ej. cuadro `2.1.3` con `ambito = BOLIVIA`) frente al desglose municipal de un departamento específico (ej. `9.2.7.1.1` de Santa Cruz), gracias a la clave unificada [territorio](../../concepts/dimensions/territorio.md).

## Consulta SQL (DuckDB)

```sql
WITH cap AS (
  SELECT anio, categoria_concepto_id, valor AS total_alta_connotacion
  FROM 'data/processed/obscd_dossier.parquet'
  WHERE cuadro = '2.1.3' AND NOT es_total
),
prop_sc AS (
  SELECT anio, categoria_concepto_id, valor AS delitos_propiedad
  FROM 'data/processed/obscd_dossier.parquet'
  WHERE cuadro = '9.2.7.1.1' AND NOT es_total
)
SELECT
  t.nombre_canonico AS municipio,
  t.departamento_iso,
  cap.anio,
  cap.total_alta_connotacion,
  prop_sc.delitos_propiedad,
  ROUND(100.0 * prop_sc.delitos_propiedad / NULLIF(cap.total_alta_connotacion, 0), 2) AS pct_propiedad
FROM cap
JOIN prop_sc USING (anio, categoria_concepto_id)
JOIN 'data/processed/dimensiones/dim_territorios.parquet' t
  ON t.territorio_id = cap.categoria_concepto_id
ORDER BY cap.anio, municipio;
```
