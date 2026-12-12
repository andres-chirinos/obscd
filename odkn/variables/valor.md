---
type: Variable
title: Valor Numérico Observado (`valor`)
description: Magnitud numérica extraída de la celda de datos original (conteo absoluto, tasa, densidad, porcentaje o superficie).
resource: /datasets/datapackage.yaml#obscd_dossier/valor
tags:
- variable
- medida
- cuantitativa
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
      es: Valor Numérico Observado (`valor`)
    alt_label:
      es:
      - valor
  relations:
  - predicate: skos:related
    path: /concepts/medidas_y_unidades.md
  - predicate: skos:related
    path: /rules/no_doble_conteo.md
  - predicate: skos:related
    path: /metrics/denuncias_absolutas.md
---

# Valor Numérico Observado (`valor`)

## Semántica y Reglas de Agregación

Almacena el valor numérico de cada celda des-pivotada de [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp]. Su interpretación depende siempre de `unidad_id`, `sujeto_estadistico`, `es_total` y `nivel`.

- **Agregación aditiva (`SUM(valor)`):** Válida únicamente cuando `unidad_id = 'numero'`, `es_total = FALSE` y se fija un único `nivel` dentro de un mismo `cuadro` y `sujeto_estadistico`.
- **Indicadores no aditivos:** Las tasas y densidades (`tasa_100k_hab`, `tasa_100_km2`, etc.) nunca deben sumarse entre territorios; consúltese [No Doble Conteo](../rules/no_doble_conteo.md) y [Medidas y Unidades](../concepts/medidas_y_unidades.md).

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
