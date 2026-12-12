---
type: Variable
title: Identificador Canónico de Unidad de Medida (`unidad_id`)
description: Clave foránea hacia dim_unidades que distingue conteos absolutos, tasas poblacionales, densidades territoriales,
  porcentajes y promedios diarios.
resource: /datasets/datapackage.yaml#obscd_dossier/unidad_id
tags:
- variable
- unidades
- qudt
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
sources:
- id: src-dp
  resource: /datasets/datapackage.yaml
  title: Paquete Frictionless v2.0 de datasets OBSCD
x-odkn:
  labels:
    pref_label:
      es: Identificador Canónico de Unidad de Medida (`unidad_id`)
    alt_label:
      es:
      - unidad_id
  relations:
  - predicate: dct:conformsTo
    path: /classifications/dim_unidades.md
  - predicate: skos:closeMatch
    ref: wd:Q47574
  - predicate: skos:related
    path: /concepts/unidades_medida.md
---

# Identificador Canónico de Unidad de Medida (`unidad_id`)

## Semántica y Comparabilidad

Clasifica la escala metrológica de `valor` en [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp] conforme a [dim_unidades](../classifications/dim_unidades.md): `numero`, `tasa_100k_hab`, `tasa_1000_hab`, `tasa_100_km2`, `tasa_1000_km2`, `promedio_diario_anual`, `porcentaje` y `km2`.

- Nunca agregue ni compare directamente registros con distinto `unidad_id`.
- Véase [Vocabulario de Unidades de Medida](../concepts/unidades_medida.md) y [Tasas, Densidades y Promedios Diarios](../metrics/tasas_e_indicadores.md).

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
