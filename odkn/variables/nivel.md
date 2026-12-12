---
type: Variable
title: Nivel Jerárquico de Categoría (`nivel`)
description: Profundidad jerárquica en la columna A de la tabla original (0 raíz/padre, 1 subcategoría indentada).
resource: /datasets/datapackage.yaml#obscd_dossier/nivel
tags:
- variable
- jerarquia
- anti-doble-conteo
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
      es: Nivel Jerárquico de Categoría (`nivel`)
    alt_label:
      es:
      - nivel
  relations:
  - predicate: skos:related
    path: /rules/no_doble_conteo.md
  - predicate: skos:related
    path: /concepts/medidas_y_unidades.md
---

# Nivel Jerárquico de Categoría (`nivel`)

## Semántica Jerárquica

Codifica la profundidad extraída por `unpivotr` en las tablas con filas padre e hija dentro de [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp] (`0` = categoría raíz o subtotal padre, `1` = subcategoría desglosada).

En cuadros bivariados con totales numéricos en filas padre (por ejemplo cuadro `3.1.2.2`, donde `Hombres` está en `nivel = 0` y los grupos de edad en `nivel = 1`), filtre **un solo nivel** (`nivel = 1` o `nivel = 0`) además de `es_total = FALSE`. Véase [Regla de No Doble Conteo](../rules/no_doble_conteo.md).

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
