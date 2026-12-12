---
type: Variable
title: Indicador de Cifra Preliminar (`preliminar`)
description: Bandera booleana que identifica encabezados marcados con (p) en los cuadros oficiales OBSCD (gestión 2025).
resource: /datasets/datapackage.yaml#obscd_dossier/preliminar
tags:
- variable
- preliminar
- calidad-datos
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
      es: Indicador de Cifra Preliminar (`preliminar`)
    alt_label:
      es:
      - preliminar
  relations:
  - predicate: skos:related
    path: /rules/datos_preliminares_2025.md
  - predicate: skos:related
    path: /concepts/medidas_y_unidades.md
---

# Indicador de Cifra Preliminar (`preliminar`)

## Semántica de Calidad

Marca con `TRUE` las observaciones cuya columna fuente en Excel lleva el sufijo `(p)` (ej. `2025(p)`) en [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp], advirtiendo que los registros pueden estar sujetos a consolidación institucional posterior.

Consulte [Regla sobre Datos Preliminares 2025](../rules/datos_preliminares_2025.md) antes de calcular variaciones interanuales o cierres históricos.

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
