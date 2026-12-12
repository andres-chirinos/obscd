---
type: Attested Computation
title: Cruce Nacional vs Departamental y Municipal
description: Consulta DuckDB reproducible para cruzar denuncias en ciudades capitales (cuadros nacionales) con cuadros municipales
  departamentales.
runtime: duckdb
parameters:
- name: cuadro_capitales
  type: string
  description: Código del cuadro nacional de ciudades capitales y El Alto (por defecto '2.1.3').
- name: cuadro_departamental
  type: string
  description: Código del cuadro municipal departamental a cruzar (por defecto '9.2.7.1.1').
tags:
- computation
- join
- sql
- duckdb
- territorio
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
sources:
- id: src-dossier
  resource: /datasets/obscd_dossier.md
  title: E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)
- id: src-territorios
  resource: /classifications/dim_territorios.md
  title: Clasificador Territorial Armonizado (dim_territorios)
x-odkn:
  labels:
    pref_label:
      es: Cruce Nacional vs Departamental y Municipal
  lineage:
  - relation: prov:used
    path: /datasets/obscd_dossier.md
  - relation: prov:used
    path: /classifications/dim_territorios.md
  relations:
  - predicate: skos:related
    path: /concepts/territorio.md
  - predicate: skos:related
    path: /rules/no_doble_conteo.md
---

# Cruce Nacional vs Departamental y Municipal

## Propósito

Permite comparar los registros de capitales de departamento y El Alto (ej. cuadro `2.1.3` con `ambito = BOLIVIA`) en [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dossier] frente al desglose municipal de un departamento específico (ej. `9.2.7.1.1` de Santa Cruz), gracias a la clave unificada `categoria_concepto_id` de [dim_territorios](../classifications/dim_territorios.md)[^src-territorios] y [Taxonomía Territorial](../concepts/territorio.md).

# Computation

```sql
WITH cap AS (
  SELECT anio, categoria_concepto_id, valor AS total_alta_connotacion
  FROM 'data/processed/obscd_dossier.parquet'
  WHERE cuadro = $cuadro_capitales AND NOT es_total
),
prop_sc AS (
  SELECT anio, categoria_concepto_id, valor AS delitos_propiedad
  FROM 'data/processed/obscd_dossier.parquet'
  WHERE cuadro = $cuadro_departamental AND NOT es_total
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

[^src-dossier]: Dataset principal `obscd_dossier`.
[^src-territorios]: Clasificador territorial `dim_territorios`.
