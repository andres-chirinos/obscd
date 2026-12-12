---
type: Dataset
title: Métricas Departamentales Resumen de Seguridad Ciudadana (2019–2025p)
description: Tabla analítica derivada (110 series × 37 columnas) con tasas por 100k hab., variaciones, CAGR, tendencias Theil-Sen/Mann-Kendall
  y cociente de localización para Bolivia y sus 9 departamentos.
resource: /datasets/metricas_departamentales_resumen.csv
tags:
- seguridad-ciudadana
- bolivia
- departamentos
- indicadores
- tendencias
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
sources:
- id: src-dossier
  resource: /datasets/obscd_dossier.md
  title: E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)
- id: src-dp
  resource: /datasets/datapackage.yaml
  title: Paquete Frictionless v2.0 de datasets OBSCD
x-odkn:
  labels:
    pref_label:
      es: Métricas Departamentales Resumen OBSCD (2019–2025p)
      en: OBSCD Departmental Summary Metrics (2019–2025p)
    alt_label:
      es:
      - Panel Departamental OBSCD
      - Tendencias Departamentales de Seguridad Ciudadana
  coverage:
    temporal:
      start: '2019-01-01'
      end: '2025-12-31'
      accrual_periodicity: P1Y
    spatial_bbox:
    - -69.64
    - -22.9
    - -57.45
    - -9.67
  metadata:
  - path: /datasets/datapackage.yaml
    sha256: 2ec452cca3ffd035b32015317f4f06a768dd37c6c267c947596ab623615ac485
    standard: datapackage/2.0
    format: yaml
  contracts:
  - path: /datasets/metricas_departamentales_resumen.schema.json
    sha256: 3cb4d25ca2098d99a82179ae0d6260f1326649112a5e6e38b3087697ab448914
    standard: tableschema/2.0
    format: json
  distributions:
  - path: /datasets/metricas_departamentales_resumen.csv
    sha256: 4a27032fbd8c23bf25822b6d19d72c188c2a5349be3be654f08f6cc43676f08e
    byte_size: 32332
    media_type: text/csv
    format: csv
    title: Métricas departamentales resumen (CSV)
  lineage:
  - relation: prov:wasDerivedFrom
    path: /datasets/obscd_dossier.md
    title: Tabla de hechos consolidada obscd_dossier
  - relation: prov:wasGeneratedBy
    ref: https://raw.githubusercontent.com/andres-chirinos/obscd/main/analysis/compute_dept_metrics.py
    engine: python/stdlib
    job: compute_dept_metrics
    repository: https://github.com/andres-chirinos/obscd
    title: Cálculo reproducible de métricas departamentales
    sha256: d3c4ca65eb7c35e9af97e04f80e5dab2e3c5a54d39af365ca9968c7cefacc3ad
  relations:
  - predicate: dct:spatial
    ref: wd:Q750
  - predicate: dcat:theme
    ref: wd:Q83267
  - predicate: skos:related
    path: /classifications/dim_territorios.md
  - predicate: skos:related
    path: /metrics/tasas_e_indicadores.md
---

# Métricas Departamentales Resumen de Seguridad Ciudadana (2019–2025p)

## Descripción Analítica

Dataset analítico derivado de [E-Dossier OBSCD](obscd_dossier.md)[^src-dossier] con **110 filas × 37 columnas** que sintetiza 11 series delictivas (Alta Connotación Social, apartados 03–11 y Feminicidio) para el agregado nacional (`BO`) y los 9 departamentos de Bolivia (`BO-B` a `BO-T`).

Incluye volúmenes anuales `2019–2025(p)`, participaciones nacionales, tasas por 100.000 habitantes, promedios diarios, densidades territoriales, variaciones acumuladas e interanuales, tasa de crecimiento anual compuesta (CAGR), pendiente robusta de Theil-Sen, prueba de tendencia de Mann-Kendall y cociente de localización (LQ).

## Contrato y Gobernanza

- **Contrato físico:** [metricas_departamentales_resumen.schema.json](metricas_departamentales_resumen.schema.json) y [datapackage.yaml](datapackage.yaml)[^src-dp].
- **Reglas aplicables:** [Datos Preliminares 2025](../rules/datos_preliminares_2025.md) y [Regla de No Doble Conteo](../rules/no_doble_conteo.md).
- **Informe asociado:** [Informes y Estudios Comparados](../references/informes_y_estudios.md).

[^src-dossier]: Dataset base `obscd_dossier` del E-Dossier OBSCD.
[^src-dp]: Paquete Frictionless v2.0 local (`datasets/datapackage.yaml`).
