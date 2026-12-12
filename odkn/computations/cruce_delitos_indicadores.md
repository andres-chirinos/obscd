---
type: Attested Computation
title: Cruce Denuncias Absolutas vs Tasas e Indicadores
description: Consulta DuckDB reproducible para relacionar volúmenes absolutos de denuncias con tasas por habitantes, densidad
  territorial y promedios diarios.
runtime: duckdb
parameters:
- name: cuadro_absoluto
  type: string
  description: Código del cuadro en conteos absolutos (por defecto '2.1.1').
- name: cuadro_indicador
  type: string
  description: Código del cuadro de indicador/densidad correspondiente (por defecto '13.3.1.1').
tags:
- computation
- join
- sql
- duckdb
- indicadores
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
sources:
- id: src-dossier
  resource: /datasets/obscd_dossier.md
  title: E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)
- id: src-unidades
  resource: /classifications/dim_unidades.md
  title: Clasificador de Unidades de Medida (dim_unidades)
x-odkn:
  labels:
    pref_label:
      es: Cruce Denuncias Absolutas vs Tasas e Indicadores
  lineage:
  - relation: prov:used
    path: /datasets/obscd_dossier.md
  - relation: prov:used
    path: /classifications/dim_unidades.md
  relations:
  - predicate: skos:related
    path: /concepts/delito.md
  - predicate: skos:related
    path: /concepts/unidades_medida.md
  - predicate: skos:related
    path: /metrics/tasas_e_indicadores.md
---

# Cruce Denuncias Absolutas vs Tasas e Indicadores

## Propósito

Combina cuadros absolutos (`unidad_id = 'numero'`) con indicadores derivados (`tasa_100_km2`, `promedio_diario_anual`, `tasa_100k_hab`) en [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dossier] usando `ambito_iso`, `anio` y `categoria_concepto_id`, respetando la separación metrológica definida en [dim_unidades](../classifications/dim_unidades.md)[^src-unidades], [Taxonomía de Delitos](../concepts/delito.md) y [Vocabulario de Unidades](../concepts/unidades_medida.md).

# Computation

```sql
SELECT
  a.anio,
  a.categoria_hoja_normalizada AS grupo_delito,
  a.valor AS denuncias_absolutas,
  t.valor AS denuncias_por_100_km2
FROM 'data/processed/obscd_dossier.parquet' a
JOIN 'data/processed/obscd_dossier.parquet' t
  USING (ambito_iso, anio, categoria_concepto_id)
WHERE a.cuadro = $cuadro_absoluto
  AND t.cuadro = $cuadro_indicador
  AND NOT a.es_total
ORDER BY a.anio, a.valor DESC;
```

[^src-dossier]: Dataset principal `obscd_dossier`.
[^src-unidades]: Clasificador de unidades de medida `dim_unidades`.
