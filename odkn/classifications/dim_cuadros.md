---
type: Classification
title: Clasificador Maestro de Cuadros Estadísticos OBSCD (dim_cuadros)
description: Clasificador controlado dim_cuadros (556 registros únicos) con contrato Table Schema v2.0 para cruces semánticos
  del E-Dossier OBSCD.
resource: /classifications/dim_cuadros.csv
tags:
- clasificacion
- dimension
- bolivia
- obscd
- dim_cuadros
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
sources:
- id: src-cls-dp
  resource: /classifications/datapackage.yaml
  title: Paquete Frictionless v2.0 de clasificaciones OBSCD
- id: src-cls-schema
  resource: /classifications/dim_cuadros.schema.json
  title: Table Schema v2.0 de dim_cuadros
x-odkn:
  labels:
    pref_label:
      es: Catálogo Maestro de Cuadros OBSCD
      en: OBSCD Statistical Tables Catalog
    alt_label:
      es:
      - dim_cuadros
      - Catálogo de Cuadros E-Dossier
  metadata:
  - path: /classifications/datapackage.yaml
    sha256: bc65a3d18373b04f2360ae0d39fef7236a77859af8a8660bbf0c9b3c8fa6a796
    standard: datapackage/2.0
    format: yaml
  contracts:
  - path: /classifications/dim_cuadros.schema.json
    sha256: 95e4f1b95b018511c8f4f321237883147d4354738712417e51e3a7bcc61a238e
    standard: tableschema/2.0
    format: json
  distributions:
  - path: /classifications/dim_cuadros.csv
    sha256: a75ee9259dff15db7f565d77b19a7a10a8a56b95b6528e09eb1551751975242e
    byte_size: 429793
    media_type: text/csv
    format: csv
    title: Lista de códigos dim_cuadros (CSV)
  lineage:
  - relation: prov:wasGeneratedBy
    ref: https://raw.githubusercontent.com/andres-chirinos/obscd/main/src/obscd/semantics.py
    engine: python/pandas
    job: obscd-etl semantics
    repository: https://github.com/andres-chirinos/obscd
    title: Normalizador semántico y constructor dimensional (src/obscd/semantics.py)
    sha256: b816a7be2e926d60c34d611dc68709e2e272df0b67dbd157b14848133151437b
  relations:
  - predicate: skos:related
    path: /concepts/contexto_institucional.md
  - predicate: dcat:theme
    ref: wd:Q83267
---

# Clasificador Maestro de Cuadros Estadísticos OBSCD (dim_cuadros)

## Propósito y Alcance

Catálogo maestro de todos los cuadros y gráficos del E-Dossier OBSCD con metadatos de apartado, ámbito geográfico, dimensión, sujeto estadístico, unidad, fuente, notas al pie y URL oficial.

- **Registros actuales:** 556 entradas únicas.
- **Clave primaria:** `cuadro`.
- **Distribución local (UTF-8 LF):** [dim_cuadros.csv](dim_cuadros.csv).
- **Contrato físico:** [dim_cuadros.schema.json](dim_cuadros.schema.json)[^src-cls-schema] dentro de [datapackage.yaml](datapackage.yaml)[^src-cls-dp].

## Variables y Conceptos Enlazados

- **Vocabulario conceptual:** [Consultar documentación semántica](../concepts/contexto_institucional.md)
- **Variables del dataset enlazadas:**
- [`cuadro`](../variables/cuadro.md)

[^src-cls-dp]: Paquete Frictionless v2.0 local de clasificaciones OBSCD.
[^src-cls-schema]: Contrato Table Schema v2.0 de `dim_cuadros`.
