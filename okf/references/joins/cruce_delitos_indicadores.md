---
type: Reference
title: Cruce Denuncias Absolutas vs Tasas e Indicadores
description: Patrón SQL para relacionar volúmenes absolutos de denuncias con tasas
  por habitantes, densidad territorial y promedios diarios.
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

# Cruce Denuncias Absolutas vs Tasas e Indicadores

## Propósito

Combina cuadros absolutos (`unidad_id = 'numero'`) con indicadores derivados (`tasa_100_km2`, `promedio_diario_anual`, `tasa_100k_hab`) usando `ambito_iso`, `anio` y `categoria_concepto_id` definidos en [delito](../../concepts/dimensions/delito.md) y [unidades](../../concepts/dimensions/unidades_medida.md).

## Consulta SQL (DuckDB)

```sql
SELECT
  a.anio,
  a.categoria_hoja_normalizada AS grupo_delito,
  a.valor AS denuncias_absolutas,
  t.valor AS denuncias_por_100_km2
FROM 'data/processed/obscd_dossier.parquet' a
JOIN 'data/processed/obscd_dossier.parquet' t
  USING (ambito_iso, anio, categoria_concepto_id)
WHERE a.cuadro = '2.1.1'
  AND t.cuadro = '13.3.1.1'
  AND NOT a.es_total
ORDER BY a.anio, a.valor DESC;
```
