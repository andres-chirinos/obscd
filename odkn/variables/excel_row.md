---
type: Variable
title: Fila Física Base-1 en Excel (`excel_row`)
description: Coordenada entera base-1 de la fila de celda en la hoja Excel original para trazabilidad y reconstrucción biyectiva.
resource: /datasets/datapackage.yaml#obscd_dossier/excel_row
tags:
- variable
- unpivotr
- trazabilidad
- invertibilidad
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
      es: Fila Física Base-1 en Excel (`excel_row`)
    alt_label:
      es:
      - excel_row
  relations:
  - predicate: skos:related
    path: /concepts/trazabilidad_excel.md
---

# Fila Física Base-1 en Excel (`excel_row`)

## Trazabilidad Biyectiva

Junto con `excel_col`, `archivo` y `hoja`, preserva la dirección física exacta de cada celda observada en el libro `.xlsx` original de [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp]. Permite reconstruir la matriz tabular original con `TableFlattener.invert()` y auditar cobertura del 100% con `verify_invertibility()`.

Véase [Trazabilidad e Invertibilidad Excel](../concepts/trazabilidad_excel.md).

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
