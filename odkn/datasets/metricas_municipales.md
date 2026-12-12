---
type: Dataset
title: Métricas Municipales Completas de Seguridad Ciudadana (2019–2025p)
description: Tabla analítica municipal derivada (500 series × 30 columnas) con denuncias 2019–2025(p), participación departamental,
  variaciones, CAGR y tendencias Theil-Sen/Mann-Kendall.
resource: /datasets/metricas_municipales_completas.csv
tags:
- seguridad-ciudadana
- bolivia
- municipios
- concentracion-espacial
- indicadores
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
      es: Métricas Municipales Completas OBSCD (2019–2025p)
      en: OBSCD Complete Municipal Metrics (2019–2025p)
    alt_label:
      es:
      - Panel Municipal OBSCD
      - Concentración Espacial Municipal Bolivia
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
  - path: /datasets/metricas_municipales_completas.schema.json
    sha256: 9d0d4c9c6031858adf0617b108fd8461361bfec13c791baec85f6ca93687f27a
    standard: tableschema/2.0
    format: json
  distributions:
  - path: /datasets/metricas_municipales_completas.csv
    sha256: 00b33810873c954476afcc63357463b33841ba14124c16f8f1cb2f6dfc8b0133
    byte_size: 113305
    media_type: text/csv
    format: csv
    title: Métricas municipales completas (CSV)
  lineage:
  - relation: prov:wasDerivedFrom
    path: /datasets/obscd_dossier.md
    title: Tabla de hechos consolidada obscd_dossier
  - relation: prov:wasGeneratedBy
    ref: https://raw.githubusercontent.com/andres-chirinos/obscd/main/analysis/compute_muni_metrics.py
    engine: python/stdlib
    job: compute_muni_metrics
    repository: https://github.com/andres-chirinos/obscd
    title: Cálculo reproducible de métricas municipales
    sha256: 10f83440ddec9434f941547b656df35b44cacdb7e09034f8adc3bb60e0ea395f
  relations:
  - predicate: dct:spatial
    ref: wd:Q750
  - predicate: dcat:theme
    ref: wd:Q83267
  - predicate: skos:related
    path: /classifications/dim_territorios.md
  - predicate: skos:related
    path: /concepts/territorio.md
---

# Métricas Municipales Completas de Seguridad Ciudadana (2019–2025p)

## Descripción Analítica

Dataset analítico municipal derivado de [E-Dossier OBSCD](obscd_dossier.md)[^src-dossier] con **500 filas × 30 columnas** armonizadas mediante claves canónicas `BO-X:<MUNICIPIO>` para distinguir municipios homónimos (p. ej. `BO-C:ENTRE_RIOS` vs `BO-T:ENTRE_RIOS`) y diferenciar capitales departamentales y El Alto frente a la categoría agregada *Resto de municipios*.

## Contrato y Gobernanza

- **Contrato físico:** [metricas_municipales_completas.schema.json](metricas_municipales_completas.schema.json) y [datapackage.yaml](datapackage.yaml)[^src-dp].
- **Reglas aplicables:** [Datos Preliminares 2025](../rules/datos_preliminares_2025.md) y [Taxonomía Territorial](../concepts/territorio.md).
- **Informe asociado:** [Informes y Estudios Comparados](../references/informes_y_estudios.md).

[^src-dossier]: Dataset base `obscd_dossier` del E-Dossier OBSCD.
[^src-dp]: Paquete Frictionless v2.0 local (`datasets/datapackage.yaml`).
