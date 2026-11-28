---
type: Metric
title: Denuncias Registradas (Conteo Absoluto)
description: Conteo anual de denuncias recibidas por la Policía Boliviana según tipología,
  territorio o perfil demográfico.
tags:
- metrica
- denuncias
- conteo
status: stable
generated:
  by: process:obscd-etl
  at: '2026-11-27T04:27:44Z'
verified:
- by: process:unpivotr-invertibility
  at: '2026-11-27T04:27:44Z'
---

# Denuncias Registradas (Conteo Absoluto)

## Definición Operativa

Mide el número absoluto de denuncias registradas (`unidad_id = 'numero'`) por la Policía Boliviana o compiladas por UNODC, acorde a [unidades de medida](../../concepts/dimensions/unidades_medida.md).

$$\text{Denuncias}(t, g, c) = \sum_{i \in (t, g, c)} \text{valor}_i \quad \text{con } \texttt{es\_total} = \text{FALSE}$$

## Regla de Agregación

- Filtre siempre `unidad_id = 'numero'` y `es_total = FALSE`.
- En tablas con filas padre numéricas (`nivel = 0` y `nivel = 1`), seleccione un único `nivel` para evitar duplicación.
