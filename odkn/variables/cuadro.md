---
type: Variable
title: Código de Cuadro OBSCD (`cuadro`)
description: Clave foránea que identifica cada uno de los 556 cuadros o gráficos oficiales del E-Dossier OBSCD.
resource: /datasets/datapackage.yaml#obscd_dossier/cuadro
tags:
- variable
- identificador
- clave-foranea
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
      es: Código de Cuadro OBSCD (`cuadro`)
    alt_label:
      es:
      - cuadro
  relations:
  - predicate: dct:conformsTo
    path: /classifications/dim_cuadros.md
  - predicate: skos:related
    path: /concepts/identificadores_y_claves.md
---

# Código de Cuadro OBSCD (`cuadro`)

## Semántica y Uso Analítico

Identifica de forma unívoca el cuadro o gráfico estadístico de origen dentro de [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp] (por ejemplo `2.1.1`, `3.1.2.2`, `9.2.7.1.1`, `13.3.1.1`). Funciona como clave foránea hacia [dim_cuadros](../classifications/dim_cuadros.md), donde se almacenan el título completo, la fuente institucional (`Policía Boliviana.` o `UNODC.`), las notas al pie y la URL oficial de descarga.

## Reglas de Cruce

- Cada cuadro define un corte analítico específico (`apartado_id`, `ambito_iso`, `dimension_id`, `sujeto_estadistico`, `unidad_id`).
- No sume filas provenientes de distintos cuadros sin verificar equivalencia de `sujeto_estadistico` y `unidad_id` (véase [No Doble Conteo](../rules/no_doble_conteo.md)).

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
