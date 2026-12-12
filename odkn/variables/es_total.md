---
type: Variable
title: Indicador de Fila Total Agregada (`es_total`)
description: Bandera booleana que marca filas agregadas (TOTAL, Total, NACIONAL) presentes en las hojas Excel originales.
resource: /datasets/datapackage.yaml#obscd_dossier/es_total
tags:
- variable
- anti-doble-conteo
- agregacion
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
      es: Indicador de Fila Total Agregada (`es_total`)
    alt_label:
      es:
      - es_total
  relations:
  - predicate: skos:related
    path: /rules/no_doble_conteo.md
  - predicate: skos:related
    path: /concepts/medidas_y_unidades.md
---

# Indicador de Fila Total Agregada (`es_total`)

## Semántica Operativa

Los cuadros originales del OBSCD incluyen filas de cierre (`TOTAL`, `Total`, `NACIONAL`) junto a sus desgloses. En [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp], dichas filas se conservan para garantizar invertibilidad del 100% hacia Excel, pero se etiquetan con `es_total = TRUE`.

- **Para sumar componentes:** Filtre obligatoriamente `WHERE es_total = FALSE`.
- **Para leer el total oficial publicado del cuadro:** Filtre `WHERE es_total = TRUE`.

Véase [Regla de No Doble Conteo](../rules/no_doble_conteo.md).

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
