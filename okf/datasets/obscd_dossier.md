---
type: dataset
title: E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)
description: Dataset estadístico integral del Ministerio de Gobierno / OBSCD extraído
  mediante unpivotr con verificación biyectiva y armonización semántica OKF v0.2.
resource: https://obscd.mingobierno.gob.bo/node/350
tags:
- bolivia
- seguridad-ciudadana
- obscd
- delitos
- violencia
- okf
status: stable
policy: allow_all
skos:
- http://www.wikidata.org/entity/Q750
- http://www.wikidata.org/entity/Q83267
- https://schema.org/GovernmentData
dimensions:
- apartado_id
- ambito_iso
- dimension_id
- sujeto_estadistico
- categoria_concepto_id
- unidad_id
- anio
contracts:
- type: datapackage
  path: ../../datapackage.json
freshness:
  cadence: P1Y
generated:
  by: process:obscd-etl
  at: '2026-11-27T04:27:44Z'
verified:
- by: process:unpivotr-invertibility
  at: '2026-11-27T04:27:44Z'
sources:
- id: obscd-node-350
  resource: https://obscd.mingobierno.gob.bo/node/350
  title: E-Dossier de Seguridad Ciudadana - OBSCD
lineage:
  source:
  - url: https://obscd.mingobierno.gob.bo/node/350
  transformations:
  - tool: ../../src/obscd/extractor.py
    type: python_script
    hash: sha256:5fe818f4547ec2c336bcfeab37fdf133723fd8000d268d35837a92beb1720eda
  - tool: ../../src/obscd/semantics.py
    type: python_script
    hash: sha256:81f9b44abab1f16b6d2296248d765a1a4e4c390bd1b5b57d84071fcd13ebfa43
  version: 1.0.0
  updated_at: '2026-11-27T04:27:44Z'
---

# E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)

## Description & Domain Context

Este conjunto de datos consolida los 556 cuadros estadísticos oficiales publicados por el **Observatorio Boliviano de Seguridad Ciudadana y Lucha Contra las Drogas (OBSCD)**[^obscd-node-350] en formato tabular normalizado (*tidy data*), abarcando delitos de alta connotación social, violencia familiar, delitos contra la vida, libertad sexual, trata y tráfico, propiedad, armas de fuego, avasallamientos, comparativo internacional e indicadores poblacionales y territoriales.

## Methodology, Scope & Biases

- **Extracción biyectiva (`unpivotr`):** Las 556 hojas Excel originales fueron des-pivotadas preservando coordenadas exactas (`excel_row`, `excel_col`) y auditadas con `verify_invertibility()` (100% de cobertura sobre celdas no triviales).
- **Reglas de agregación:** Filtre `es_total = FALSE` antes de sumar, respete un único `nivel` en cuadros jerárquicos bivariados y no mezcle distintas unidades (`unidad_id`). Consulte [Metodología y Fuentes](../references/metodologia_fuentes.md).

## Operational Interaction & Example Queries

```python
import pandas as pd

df = pd.read_parquet("data/processed/obscd_dossier.parquet")
dim_terr = pd.read_parquet("data/processed/dimensiones/dim_territorios.parquet")

# Ejemplo: evolución de delitos por grupo en Bolivia sin doble conteo
resumen = df[(df["cuadro"] == "2.1.1") & (~df["es_total"])].pivot(
    index="categoria_hoja_normalizada", columns="anio", values="valor"
)
print(resumen)
```

## Data Dictionary & Semantic Anchors

- [Tabla de Hechos obscd_dossier](../tables/obscd_dossier.md)
- [Tablas Dimensionales (Esquema Estrella)](../tables/index.md)
- [Guías de Cruce (Joins)](../references/joins/index.md)
- [Métricas e Indicadores](../references/metrics/index.md)

[^obscd-node-350]: E-Dossier de Seguridad Ciudadana - OBSCD
