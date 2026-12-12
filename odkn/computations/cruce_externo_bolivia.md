---
type: Attested Computation
title: Cruce con Fuentes Externas de Bolivia (INE / Censo / UNODC)
description: Consulta DuckDB y claves de interoperabilidad para enlazar datos OBSCD con proyecciones del INE, Censo 2024 o
  catálogos externos.
runtime: duckdb
parameters:
- name: cuadro_fuente
  type: string
  description: Código del cuadro OBSCD departamental o nacional a proyectar con claves ISO/INE (por defecto '2.1.2').
- name: anio_objetivo
  type: integer
  description: Año calendario de corte para el cruce con proyecciones externas (ej. 2024).
tags:
- computation
- join
- sql
- duckdb
- ine
- interoperabilidad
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
      es: Cruce con Fuentes Externas de Bolivia (INE / Censo / UNODC)
  lineage:
  - relation: prov:used
    path: /datasets/obscd_dossier.md
  - relation: prov:used
    path: /classifications/dim_territorios.md
  relations:
  - predicate: skos:related
    path: /concepts/territorio.md
  - predicate: dct:spatial
    ref: wd:Q750
---

# Cruce con Fuentes Externas de Bolivia (INE / Censo / UNODC)

## Propósito

Prepara agregados por departamento o país de [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dossier] con claves estándar compatibles con proyecciones del INE, Censo 2024, UNODC y catálogos DatosBolivia ([dim_territorios](../classifications/dim_territorios.md)[^src-territorios], [Taxonomía Territorial](../concepts/territorio.md)):

1. **Departamentos de Bolivia:** `ambito_iso` (`BO-H`..`BO-N`) o `ambito_ine_depto` (`01`–`09`).
2. **Países de América Latina:** `categoria_codigo_estandar` (ISO 3166-1 alpha-3: `BOL`, `ARG`, `BRA`, `CHL`, etc.) o `categoria_concepto_uri` (Wikidata).
3. **Dimensión Sexo:** `categoria_codigo_estandar` (`M`, `F`, `U`, estándar ISO 5218).

# Computation

```sql
SELECT
  t.codigo_estandar AS departamento_iso,
  f.ambito_ine_depto,
  t.nombre_canonico AS departamento,
  t.concepto_uri AS wikidata_uri,
  f.anio,
  SUM(f.valor) AS denuncias
FROM 'data/processed/obscd_dossier.parquet' f
JOIN 'data/processed/dimensiones/dim_territorios.parquet' t
  ON t.territorio_id = f.categoria_concepto_id
WHERE f.cuadro = $cuadro_fuente
  AND f.anio = $anio_objetivo
  AND f.unidad_id = 'numero'
  AND NOT f.es_total
GROUP BY 1, 2, 3, 4, 5
ORDER BY denuncias DESC;
```

[^src-dossier]: Dataset principal `obscd_dossier`.
[^src-territorios]: Clasificador territorial `dim_territorios`.
