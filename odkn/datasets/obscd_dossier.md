---
type: Dataset
title: E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)
description: Conjunto estadístico integral del Ministerio de Gobierno / OBSCD (556 cuadros, 56,434 observaciones, 2019–2025)
  des-pivotado con unpivotr y armonizado bajo ODKN v0.3/v0.4.
resource: https://obscd.mingobierno.gob.bo/node/350
tags:
- seguridad-ciudadana
- bolivia
- obscd
- delitos
- violencia
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
sources:
- id: obscd-node-350
  resource: https://obscd.mingobierno.gob.bo/node/350
  title: E-Dossier de Seguridad Ciudadana — OBSCD
- id: contrato-dp
  resource: /datasets/datapackage.yaml
  title: Paquete Frictionless v2.0 de datasets OBSCD
- id: contrato-odcs
  resource: /datasets/obscd_dossier.odcs.yaml
  title: Contrato ODCS v3.2.0 de obscd_dossier
x-odkn:
  labels:
    pref_label:
      es: E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)
      en: Bolivia Citizen Security E-Dossier (OBSCD)
    alt_label:
      es:
      - OBSCD E-Dossier
      - Estadísticas de Seguridad Ciudadana de Bolivia
      - Denuncias Policía Boliviana 2019–2025
      en:
      - OBSCD Bolivia Crime Statistics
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
    license: CC-BY-4.0
    publisher:
      name: Observatorio Boliviano de Seguridad Ciudadana y Lucha Contra las Drogas (OBSCD)
      ref: https://obscd.mingobierno.gob.bo/node/350
  contracts:
  - path: /datasets/obscd_dossier.schema.json
    sha256: c2b2e78bf7c83745b10c13ab585c7d258be1c37544ef68b0d04ef71292445144
    standard: tableschema/2.0
    format: json
    title: Table Schema v2.0 de obscd_dossier (39 campos)
  - path: /datasets/obscd_dossier.odcs.yaml
    sha256: 4c33d902351a7537839a5168f23ee6c28474478a97d9217aaa54edd5bf2cefb7
    standard: odcs/3.2.0
    format: yaml
    title: Data Contract ODCS v3.2.0 de obscd_dossier
  distributions:
  - ref: https://raw.githubusercontent.com/andres-chirinos/obscd/main/data/processed/obscd_dossier.parquet
    sha256: 382f7c3ab8b49b2cee21814a6a73cf5215f531c8aeb6a9bad5372ce16aefb4ce
    byte_size: 438606
    media_type: application/vnd.apache.parquet
    format: parquet
    title: Tabla de hechos consolidada obscd_dossier (Parquet)
  - ref: https://raw.githubusercontent.com/andres-chirinos/obscd/main/data/processed/obscd_dossier.csv
    sha256: c3807921f1297774c2473d801a84a6f72be370c02de65c1393d1d9bbed6ed640
    byte_size: 41757206
    media_type: text/csv
    format: csv
    title: Tabla de hechos consolidada obscd_dossier (CSV)
  lineage:
  - relation: prov:wasDerivedFrom
    ref: https://obscd.mingobierno.gob.bo/node/350
    title: Portal oficial OBSCD — Libros Excel del E-Dossier
  - relation: prov:wasGeneratedBy
    ref: https://raw.githubusercontent.com/andres-chirinos/obscd/main/src/obscd/extractor.py
    engine: python/unpivotr
    job: obscd-etl extract
    repository: https://github.com/andres-chirinos/obscd
    title: Extractor biyectivo unpivotr (src/obscd/extractor.py)
    sha256: 5fe818f4547ec2c336bcfeab37fdf133723fd8000d268d35837a92beb1720eda
  - relation: prov:wasGeneratedBy
    ref: https://raw.githubusercontent.com/andres-chirinos/obscd/main/src/obscd/semantics.py
    engine: python/pandas
    job: obscd-etl semantics
    repository: https://github.com/andres-chirinos/obscd
    title: Normalizador semántico y generador de dimensiones (src/obscd/semantics.py)
    sha256: b816a7be2e926d60c34d611dc68709e2e272df0b67dbd157b14848133151437b
  relations:
  - predicate: dct:spatial
    ref: wd:Q750
  - predicate: dcat:theme
    ref: wd:Q83267
  - predicate: skos:relatedMatch
    ref: schema:GovernmentData
  - predicate: skos:related
    path: /concepts/seguridad_ciudadana.md
---

# E-Dossier de Seguridad Ciudadana de Bolivia (OBSCD)

## Descripción y Alcance

Este conjunto de datos consolida los **556 cuadros estadísticos oficiales** publicados por el **Observatorio Boliviano de Seguridad Ciudadana y Lucha Contra las Drogas (OBSCD)**[^obscd-node-350] en una tabla de hechos normalizada (*tidy data*) de **56,434 observaciones × 39 columnas** (2019–2025). Cubre 13 apartados temáticos: comparativo internacional (UNODC), delitos de alta connotación social, violencia familiar, delitos contra la vida, libertad sexual, trata y tráfico, propiedad, armas de fuego, avasallamientos, infraestructura/personal policial e indicadores poblacionales y territoriales.

## Contratos Físicos y Arquitectura Contract-First

El esquema físico completo (39 campos, tipos, restricciones y claves foráneas) reside en los contratos locales [datapackage.yaml](datapackage.yaml)[^contrato-dp], [obscd_dossier.schema.json](obscd_dossier.schema.json) y [obscd_dossier.odcs.yaml](obscd_dossier.odcs.yaml)[^contrato-odcs]. La semántica detallada por columna se mantiene sin duplicación en [Variables y Schema Index](../variables/index.md) y en las 6 clasificaciones controladas de [Clasificaciones](../classifications/index.md).

## Metodología, Linaje y Reglas de Uso

- **Extracción biyectiva (`unpivotr`):** Las 556 hojas Excel originales fueron des-pivotadas preservando las coordenadas base-1 (`excel_row`, `excel_col`) y auditadas con `verify_invertibility()` (100% de cobertura sobre celdas no triviales). Véase [Trazabilidad Excel](../concepts/trazabilidad_excel.md).
- **Regla anti-doble-conteo:** Filtre siempre `es_total = FALSE`, seleccione un único `nivel` en tablas jerárquicas bivariadas y no mezcle distintos `sujeto_estadistico` ni `unidad_id`. Véase [Regla de No Doble Conteo](../rules/no_doble_conteo.md).
- **Cifras preliminares y proyecciones INE:** La gestión 2025 lleva `preliminar = TRUE` y las tasas a partir de 2024 emplean proyecciones INE REV 2025. Véase [Datos Preliminares 2025](../rules/datos_preliminares_2025.md) y [Alcance Fuentes UNODC](../rules/alcance_fuentes_unodc.md).

## Ejemplo de Consulta (DuckDB / Python)

```python
import pandas as pd

df = pd.read_parquet("data/processed/obscd_dossier.parquet")
resumen = df[(df["cuadro"] == "2.1.1") & (~df["es_total"])].pivot(
    index="categoria_hoja_normalizada", columns="anio", values="valor"
)
print(resumen)
```

## Recursos Relacionados en el Grafo ODKN

- [Clasificaciones Controladas (dim_*)](../classifications/index.md)
- [Variables y Schema Index](../variables/index.md)
- [Conceptos Semánticos](../concepts/index.md)
- [Métricas e Indicadores](../metrics/index.md)
- [Cómputos Atestiguables (DuckDB SQL)](../computations/index.md)
- [Metodología, Fuentes y Notas al Pie](../references/metodologia_fuentes.md)

[^obscd-node-350]: Portal oficial del E-Dossier de Seguridad Ciudadana — OBSCD.
[^contrato-dp]: Descriptor Frictionless Data Package v2.0 local (`datasets/datapackage.yaml`).
[^contrato-odcs]: Contrato de datos ODCS v3.2.0 (`datasets/obscd_dossier.odcs.yaml`).
