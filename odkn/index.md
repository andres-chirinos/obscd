---
okf_version: '0.3'
title: OBSCD E-Dossier de Seguridad Ciudadana de Bolivia (ODKN)
description: Paquete de conocimiento abierto ODKN v0.3/v0.4 (OKF v0.3) del E-Dossier Estadístico OBSCD (556 cuadros, 56,434
  observaciones, 2019–2025).
license: CC-BY-4.0
x-odkn:
  base_uri: https://andres-chirinos.github.io/obscd/odkn/
  tlp_ceiling: TLP:CLEAR
  trust_policy: gradual
  prefixes:
    dct: http://purl.org/dc/terms/
    dcat: http://www.w3.org/ns/dcat#
    skos: http://www.w3.org/2004/02/skos/core#
    prov: http://www.w3.org/ns/prov#
    qudt: http://qudt.org/vocab/unit/
    schema: https://schema.org/
    wd: http://www.wikidata.org/entity/
    obscd: https://andres-chirinos.github.io/obscd/odkn/
  type_map:
    Classification: data
    Crosswalk: data
---

# OBSCD E-Dossier — Paquete de Conocimiento ODKN (v0.3/v0.4)

Paquete autoexplicativo de datos abiertos sobre seguridad ciudadana en Bolivia (**556 cuadros**, **56,434 observaciones**, **2019–2025**), conforme a la arquitectura **Open Data Knowledge Network (ODKN v0.3/v0.4)** sobre **OKF v0.3**.

```mermaid
flowchart TD
  D["datasets/obscd_dossier.md"] --> CL["classifications/dim_*.md"]
  D --> V["variables/*.md + Schema Index"]
  D --> M["metrics/*.md"]
  D --> CP["computations/*.md (DuckDB)"]
  V --> CL
  V --> R["rules/*.md"]
  CL --> C["concepts/*.md (SKOS)"]
  R --> REF["references/*.md"]
```

## Datasets

* [Índice de Datasets](datasets/index.md) - Contratos Frictionless v2.0 (`datapackage.yaml`, `*.schema.json`) y ODCS v3.2.0 (`obscd_dossier.odcs.yaml`).
* [E-Dossier de Seguridad Ciudadana (OBSCD)](datasets/obscd_dossier.md) - Tabla de hechos consolidada con linaje criptográfico y distribuciones Parquet/CSV.
* [Métricas Departamentales Resumen](datasets/metricas_departamentales.md) - Panel departamental y nacional 2019–2025(p).
* [Métricas Municipales Completas](datasets/metricas_municipales.md) - Series municipales y concentración espacial 2019–2025(p).

## Clasificaciones Controladas

* [Índice de Clasificaciones](classifications/index.md) - 6 listas de códigos CSV (`dim_cuadros`, `dim_territorios`, `dim_delitos`, `dim_demografia`, `dim_tiempo`, `dim_unidades`) con Table Schema v2.0.

## Variables Contract-First

* [Índice de Variables y Schema Index](variables/index.md) - 11 variables enlazadas al contrato físico (`#obscd_dossier/<campo>`) y tabla GFM `## Schema Index`.

## Conceptos Semánticos

* [Índice de Conceptos](concepts/index.md) - 10 conceptos SKOS de dominio, taxonomías territoriales/delictivas/demográficas/temporales y semántica de columnas.

## Métricas e Indicadores

* [Índice de Métricas](metrics/index.md) - Fórmulas operativas de denuncias absolutas, tasas poblacionales, densidades y promedios diarios.

## Cómputos Atestiguables (DuckDB SQL)

* [Índice de Cómputos](computations/index.md) - 4 consultas DuckDB reproducibles para cruces territoriales, demográficos, de indicadores y externos.

## Reglas Normativas

* [Índice de Reglas](rules/index.md) - Reglas anti-doble-conteo, cifras preliminares `2025(p)` e INE REV 2025, y separación Policía Boliviana vs UNODC.

## Referencias y Estudios

* [Índice de Referencias](references/index.md) - Metodología, notas al pie extraídas de Excel, 6 informes analíticos, 38 observatorios comparados y 28 fuentes académicas.

## Registro de Curación

* [Registro de Curación](log.md) - Bitácora cronológica del paquete ODKN.
