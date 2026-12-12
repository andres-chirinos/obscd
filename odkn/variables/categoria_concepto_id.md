---
type: Variable
title: Clave Categórica Canónica Cruzable (`categoria_concepto_id`)
description: Identificador semántico armonizado de la fila categórica (territorio, delito, demografía o tiempo) para cruces
  exactos entre cuadros.
resource: /datasets/datapackage.yaml#obscd_dossier/categoria_concepto_id
tags:
- variable
- clave-canonica
- interoperabilidad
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
      es: Clave Categórica Canónica Cruzable (`categoria_concepto_id`)
    alt_label:
      es:
      - categoria_concepto_id
  relations:
  - predicate: skos:related
    path: /classifications/dim_territorios.md
  - predicate: skos:related
    path: /classifications/dim_delitos.md
  - predicate: skos:related
    path: /classifications/dim_demografia.md
  - predicate: skos:related
    path: /classifications/dim_tiempo.md
  - predicate: skos:related
    path: /concepts/identificadores_y_claves.md
---

# Clave Categórica Canónica Cruzable (`categoria_concepto_id`)

## Semántica y Uso Analítico

Unifica la etiqueta de la fila des-pivotada en un identificador estable y libre de variantes tipográficas o notas al pie dentro de [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp]:

- **Territorio:** `BO-S:SANTA_CRUZ_DE_LA_SIERRA`, `BO-C:ENTRE_RIOS` vs `BO-T:ENTRE_RIOS` ([dim_territorios](../classifications/dim_territorios.md)).
- **Delitos:** `DELITO:FEMINICIDIO`, `GRUPO:VIOLENCIA_FAMILIAR` ([dim_delitos](../classifications/dim_delitos.md)).
- **Demografía:** `SEXO:F|EDAD:00_17`, `TEMP:SOBRIO` ([dim_demografia](../classifications/dim_demografia.md)).
- **Tiempo:** `MES:01`, `DIA:1_LUN|FRANJA:00_05` ([dim_tiempo](../classifications/dim_tiempo.md)).

Consulte [Identificadores y Claves Cruzables](../concepts/identificadores_y_claves.md) y [Cruce Nacional vs Departamental](../computations/cruce_nacional_departamental.md).

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
