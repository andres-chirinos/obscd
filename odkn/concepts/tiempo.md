---
type: Concept
title: Taxonomía Temporal (Años, Meses y Franjas Horarias)
description: Estándar temporal de series anuales, mensuales (01-12) y por día de la semana (1-7) y franja de 6 horas.
tags:
- tiempo
- meses
- horarios
- estacionalidad
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
x-odkn:
  labels:
    pref_label:
      es: Taxonomía Temporal OBSCD
      en: OBSCD Temporal Taxonomy
    alt_label:
      es:
      - Estacionalidad Delictiva
      - Franjas Horarias OBSCD
  relations:
  - predicate: skos:closeMatch
    ref: wd:Q186081
  - predicate: skos:related
    path: /classifications/dim_tiempo.md
---

# Taxonomía Temporal

## Cobertura

- **Años (`anio`):** 2019 a 2025 (2025 marcado con `preliminar = TRUE`; véase [anio](../variables/anio.md) y [preliminar](../variables/preliminar.md)).
- **Meses (`MES:01`–`MES:12`):** Codificación ISO de mes `01` a `12`.
- **Día y franja horaria (`DIA:<1..7>_<DIA>|FRANJA:<HH_HH>`):** Codificación ISO de día `1` (Lunes) a `7` (Domingo) y franjas de 6 horas (`00:00 - 05:59`, `06:00 - 11:59`, `12:00 - 17:59`, `18:00 - 23:59`).

Véase el clasificador tabular en [dim_tiempo](../classifications/dim_tiempo.md).

## Catálogo de Meses y Franjas (52 conceptos)

| tiempo_concepto_id | tipo_tiempo | nombre_canonico | codigo_estandar | obs |
| :--- | :--- | :--- | :--- | ---: |
| DIA:1_LUN\|FRANJA:00_05 | dia_y_hora | Lunes > 00:00 - 05:59 | 1 | 497 |
| DIA:1_LUN\|FRANJA:06_11 | dia_y_hora | Lunes > 06:00 - 11:59 | 1 | 497 |
| DIA:1_LUN\|FRANJA:12_17 | dia_y_hora | Lunes > 12:00 - 17:59 | 1 | 497 |
| DIA:1_LUN\|FRANJA:18_23 | dia_y_hora | Lunes > 18:00 - 23:59 | 1 | 497 |
| DIA:1_LUN\|FRANJA:INDETERMINADO | dia_y_hora | Lunes > Indeterminado | 1 | 490 |
| DIA:2_MAR\|FRANJA:00_05 | dia_y_hora | Martes > 00:00 - 05:59 | 2 | 497 |
| DIA:2_MAR\|FRANJA:06_11 | dia_y_hora | Martes > 06:00 - 11:59 | 2 | 497 |
| DIA:2_MAR\|FRANJA:12_17 | dia_y_hora | Martes > 12:00 - 17:59 | 2 | 497 |
| DIA:2_MAR\|FRANJA:18_23 | dia_y_hora | Martes > 18:00 - 23:59 | 2 | 497 |
| DIA:2_MAR\|FRANJA:INDETERMINADO | dia_y_hora | Martes > Indeterminado | 2 | 490 |
| DIA:3_MIE\|FRANJA:00_05 | dia_y_hora | Miércoles > 00:00 - 05:59 | 3 | 497 |
| DIA:3_MIE\|FRANJA:06_11 | dia_y_hora | Miércoles > 06:00 - 11:59 | 3 | 497 |
| DIA:3_MIE\|FRANJA:12_17 | dia_y_hora | Miércoles > 12:00 - 17:59 | 3 | 497 |
| DIA:3_MIE\|FRANJA:18_23 | dia_y_hora | Miércoles > 18:00 - 23:59 | 3 | 497 |
| DIA:3_MIE\|FRANJA:INDETERMINADO | dia_y_hora | Miércoles > Indeterminado | 3 | 490 |
| DIA:4_JUE\|FRANJA:00_05 | dia_y_hora | Jueves > 00:00 - 05:59 | 4 | 497 |
| DIA:4_JUE\|FRANJA:06_11 | dia_y_hora | Jueves > 06:00 - 11:59 | 4 | 497 |
| DIA:4_JUE\|FRANJA:12_17 | dia_y_hora | Jueves > 12:00 - 17:59 | 4 | 497 |
| DIA:4_JUE\|FRANJA:18_23 | dia_y_hora | Jueves > 18:00 - 23:59 | 4 | 497 |
| DIA:4_JUE\|FRANJA:INDETERMINADO | dia_y_hora | Jueves > Indeterminado | 4 | 490 |
| DIA:5_VIE\|FRANJA:00_05 | dia_y_hora | Viernes > 00:00 - 05:59 | 5 | 497 |
| DIA:5_VIE\|FRANJA:06_11 | dia_y_hora | Viernes > 06:00 - 11:59 | 5 | 497 |
| DIA:5_VIE\|FRANJA:12_17 | dia_y_hora | Viernes > 12:00 - 17:59 | 5 | 497 |
| DIA:5_VIE\|FRANJA:18_23 | dia_y_hora | Viernes > 18:00 - 23:59 | 5 | 497 |
| DIA:5_VIE\|FRANJA:INDETERMINADO | dia_y_hora | Viernes > Indeterminado | 5 | 490 |
| DIA:6_SAB\|FRANJA:00_05 | dia_y_hora | Sábado > 00:00 - 05:59 | 6 | 490 |
| DIA:6_SAB\|FRANJA:06_11 | dia_y_hora | Sábado > 06:00 - 11:59 | 6 | 490 |
| DIA:6_SAB\|FRANJA:12_17 | dia_y_hora | Sábado > 12:00 - 17:59 | 6 | 490 |
| DIA:6_SAB\|FRANJA:18_23 | dia_y_hora | Sábado > 18:00 - 23:59 | 6 | 490 |
| DIA:6_SAB\|FRANJA:INDETERMINADO | dia_y_hora | Sábado > Indeterminado | 6 | 483 |
| DIA:7_DOM\|FRANJA:00_05 | dia_y_hora | Domingo > 00:00 - 05:59 | 7 | 497 |
| DIA:7_DOM\|FRANJA:06_11 | dia_y_hora | Domingo > 06:00 - 11:59 | 7 | 497 |
| DIA:7_DOM\|FRANJA:12_17 | dia_y_hora | Domingo > 12:00 - 17:59 | 7 | 497 |
| DIA:7_DOM\|FRANJA:18_23 | dia_y_hora | Domingo > 18:00 - 23:59 | 7 | 497 |
| DIA:7_DOM\|FRANJA:INDETERMINADO | dia_y_hora | Domingo > Indeterminado | 7 | 490 |
| DIA:INDETERMINADO\|FRANJA:00_05 | dia_y_hora | Indeterminado > 00:00 - 05:59 | 9 | 483 |
| DIA:INDETERMINADO\|FRANJA:06_11 | dia_y_hora | Indeterminado > 06:00 - 11:59 | 9 | 483 |
| DIA:INDETERMINADO\|FRANJA:12_17 | dia_y_hora | Indeterminado > 12:00 - 17:59 | 9 | 483 |
| DIA:INDETERMINADO\|FRANJA:18_23 | dia_y_hora | Indeterminado > 18:00 - 23:59 | 9 | 483 |
| DIA:INDETERMINADO\|FRANJA:INDETERMINADO | dia_y_hora | Indeterminado > Indeterminado | 9 | 483 |
| MES:01 | mes | Enero | 01 | 504 |
| MES:02 | mes | Febrero | 02 | 504 |
| MES:03 | mes | Marzo | 03 | 504 |
| MES:04 | mes | Abril | 04 | 504 |
| MES:05 | mes | Mayo | 05 | 504 |
| MES:06 | mes | Junio | 06 | 504 |
| MES:07 | mes | Julio | 07 | 504 |
| MES:08 | mes | Agosto | 08 | 504 |
| MES:09 | mes | Septiembre | 09 | 504 |
| MES:10 | mes | Octubre | 10 | 504 |
| MES:11 | mes | Noviembre | 11 | 504 |
| MES:12 | mes | Diciembre | 12 | 504 |
