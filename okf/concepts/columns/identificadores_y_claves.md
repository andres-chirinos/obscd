---
type: Concept
title: Columnas de Identificación y Claves Cruzables
description: Definición de claves primarias, foráneas y claves canónicas categóricas
  para cruzar cuadros OBSCD y fuentes externas.
tags:
- schema
- claves
- interoperabilidad
status: stable
generated:
  by: process:obscd-etl
  at: '2026-11-27T04:27:44Z'
verified:
- by: process:unpivotr-invertibility
  at: '2026-11-27T04:27:44Z'
---

# Columnas de Identificación y Claves Cruzables

## Descripción y Propósito

Estas columnas permiten enlazar filas del dataset unificado `obscd_dossier` con las tablas dimensionales (`dim_*`) y con otros conjuntos de datos bolivianos o internacionales sin ambigüedades ortográficas.

## Diccionario de Columnas

| Columna | Tipo | Ejemplo | Uso en Cruces |
| :--- | :--- | :--- | :--- |
| `id` | `STRING` | `2_1_1__VIOLENCIA_FAMILIAR` | Identificador único de serie temporal dentro de un cuadro (`id` + `fecha` es único). |
| `cuadro` | `STRING` | `2.1.1` | Clave foránea hacia `dim_cuadros.cuadro`. |
| `dimension_id` | `STRING` | `municipio` | Eje analítico normalizado. Unifica `Municipio` y `Municipios capitales de departamento y El Alto`. |
| `sujeto_estadistico` | `STRING` | `victima` | Distingue si la fila mide `hecho_denunciado`, `victima`, `sindicado`, `servidor_policial` o `infraestructura_policial`. |
| `categoria_concepto_id` | `STRING` | `BO-S:SANTA_CRUZ_DE_LA_SIERRA` | Clave categórica canónica cruzable entre cuadros del mismo eje temático. |
| `categoria_codigo_estandar` | `STRING` | `BO-S` / `BOL` / `F` | Código de estándar internacional (ISO 3166-2:BO, ISO 3166-1 alpha-3, ISO 5218, mes `01`–`12`, día `1`–`7`). |
| `categoria_concepto_uri` | `URI` | `http://www.wikidata.org/entity/Q750` | Anclaje semántico enlazado a Wikidata o al espacio de conceptos DatosBolivia. |
