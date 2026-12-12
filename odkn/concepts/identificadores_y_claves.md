---
type: Concept
title: Columnas de Identificación y Claves Cruzables
description: Definición de claves primarias, foráneas y claves canónicas categóricas para cruzar cuadros OBSCD y fuentes externas.
tags:
- schema
- claves
- interoperabilidad
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
x-odkn:
  labels:
    pref_label:
      es: Identificadores y Claves Cruzables
      en: Identifiers and Join Keys
    alt_label:
      es:
      - Claves Canónicas OBSCD
      - Esquema Estrella OBSCD
  relations:
  - predicate: skos:related
    path: /variables/cuadro.md
  - predicate: skos:related
    path: /variables/categoria_concepto_id.md
  - predicate: skos:related
    path: /variables/sujeto_estadistico.md
---

# Columnas de Identificación y Claves Cruzables

## Descripción y Propósito

Estas columnas permiten enlazar filas del dataset unificado [obscd_dossier](../datasets/obscd_dossier.md) con las clasificaciones dimensionales ([Clasificaciones](../classifications/index.md)) y con otros conjuntos de datos bolivianos o internacionales sin ambigüedades ortográficas.

## Diccionario Semántico

| Columna | Ejemplo | Uso en Cruces |
| :--- | :--- | :--- |
| `id` | `2_1_1__VIOLENCIA_FAMILIAR` | Identificador único de serie temporal dentro de un cuadro (`id` + `fecha` es único). |
| `cuadro` | `2.1.1` | Clave foránea hacia [dim_cuadros](../classifications/dim_cuadros.md) (véase [cuadro](../variables/cuadro.md)). |
| `dimension_id` | `municipio` | Eje analítico normalizado. Unifica `Municipio` y `Municipios capitales de departamento y El Alto`. |
| `sujeto_estadistico` | `victima` | Distingue si la fila mide `hecho_denunciado`, `victima`, `sindicado`, `servidor_policial` o `infraestructura_policial` (véase [sujeto_estadistico](../variables/sujeto_estadistico.md)). |
| `categoria_concepto_id` | `BO-S:SANTA_CRUZ_DE_LA_SIERRA` | Clave categórica canónica cruzable entre cuadros del mismo eje temático (véase [categoria_concepto_id](../variables/categoria_concepto_id.md)). |
| `categoria_codigo_estandar` | `BO-S` / `BOL` / `F` | Código de estándar internacional (ISO 3166-2:BO, ISO 3166-1 alpha-3, ISO 5218, mes `01`–`12`, día `1`–`7`). |
| `categoria_concepto_uri` | `http://www.wikidata.org/entity/Q750` | Anclaje semántico enlazado a Wikidata o al espacio de conceptos DatosBolivia. |
