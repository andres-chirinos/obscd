---
type: Attested Computation
title: Cruce Víctima vs Sindicado
description: Consulta DuckDB reproducible para contrastar perfiles demográficos, etarios y de temperancia entre víctimas y
  sindicados.
runtime: duckdb
parameters:
- name: cuadro_victimas
  type: string
  description: Código del cuadro de víctimas por sexo y grupo de edad (por defecto '3.1.2.2').
- name: cuadro_sindicados
  type: string
  description: Código del cuadro de sindicados por sexo y grupo de edad (por defecto '3.1.2.6').
tags:
- computation
- join
- sql
- duckdb
- demografia
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
sources:
- id: src-dossier
  resource: /datasets/obscd_dossier.md
  title: E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)
- id: src-demografia
  resource: /classifications/dim_demografia.md
  title: Clasificador Demográfico y Conductual (dim_demografia)
x-odkn:
  labels:
    pref_label:
      es: Cruce Víctima vs Sindicado
  lineage:
  - relation: prov:used
    path: /datasets/obscd_dossier.md
  - relation: prov:used
    path: /classifications/dim_demografia.md
  relations:
  - predicate: skos:related
    path: /concepts/demografia.md
  - predicate: skos:related
    path: /rules/no_doble_conteo.md
---

# Cruce Víctima vs Sindicado

## Propósito

Contrasta la distribución por sexo, grupo de edad o temperancia de víctimas frente a sindicados en un mismo delito y ámbito territorial dentro de [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dossier], aplicando `NOT es_total AND nivel = 1` y el vocabulario [dim_demografia](../classifications/dim_demografia.md)[^src-demografia] ([Taxonomía Demográfica](../concepts/demografia.md)).

# Computation

```sql
WITH vic AS (
  SELECT ambito_iso, anio, categoria_concepto_id, categoria_normalizada, valor AS victimas
  FROM 'data/processed/obscd_dossier.parquet'
  WHERE cuadro = $cuadro_victimas AND NOT es_total AND nivel = 1
),
sin AS (
  SELECT ambito_iso, anio, categoria_concepto_id, valor AS sindicados
  FROM 'data/processed/obscd_dossier.parquet'
  WHERE cuadro = $cuadro_sindicados AND NOT es_total AND nivel = 1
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

[^src-dossier]: Dataset principal `obscd_dossier`.
[^src-demografia]: Clasificador demográfico `dim_demografia`.
