---
type: Variable
title: Año Calendario de la Observación (`anio`)
description: Gestión calendario entera (2019–2025) correspondiente a la serie estadística observada.
resource: /datasets/datapackage.yaml#obscd_dossier/anio
tags:
- variable
- tiempo
- gestion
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
      es: Año Calendario de la Observación (`anio`)
    alt_label:
      es:
      - anio
  relations:
  - predicate: dct:conformsTo
    path: /classifications/dim_tiempo.md
  - predicate: skos:closeMatch
    ref: wd:Q186081
  - predicate: skos:related
    path: /concepts/tiempo.md
---

# Año Calendario de la Observación (`anio`)

## Semántica y Cobertura

Representa el año calendario entero (`2019`–`2025`) de cada observación de [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp], sincronizado con la fecha canónica `fecha` (`YYYY-01-01`) y el texto `periodo`.

- La gestión `2025` corresponde a cifras preliminares (`preliminar = TRUE`).
- A partir de `2024`, las tasas por habitantes del OBSCD emplean las proyecciones poblacionales INE REV 2025. Véase [Datos Preliminares 2025](../rules/datos_preliminares_2025.md).

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
