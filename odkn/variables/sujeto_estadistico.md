---
type: Variable
title: Sujeto Estadístico Medido (`sujeto_estadistico`)
description: 'Unidad de conteo del cuadro: hecho_denunciado, victima, sindicado, servidor_policial o infraestructura_policial.'
resource: /datasets/datapackage.yaml#obscd_dossier/sujeto_estadistico
tags:
- variable
- sujeto
- victima
- sindicado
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
      es: Sujeto Estadístico Medido (`sujeto_estadistico`)
    alt_label:
      es:
      - sujeto_estadistico
  relations:
  - predicate: skos:related
    path: /concepts/identificadores_y_claves.md
  - predicate: skos:related
    path: /rules/no_doble_conteo.md
  - predicate: skos:related
    path: /concepts/demografia.md
---

# Sujeto Estadístico Medido (`sujeto_estadistico`)

## Dominio Controlado

En [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp], distingue qué entidad cuenta cada cuadro:

- `hecho_denunciado`: denuncias registradas de hechos delictivos.
- `victima`: personas registradas como víctimas en denuncias.
- `sindicado`: personas registradas como presuntos autores o sindicados.
- `servidor_policial`: efectivos policiales.
- `infraestructura_policial`: unidades, módulos o estaciones policiales.

Una misma denuncia puede involucrar múltiples víctimas o múltiples sindicados; por ello nunca deben sumarse filas con distinto `sujeto_estadistico`. Véase [Cruce Víctima vs Sindicado](../computations/cruce_victima_sindicado.md).

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
