---
type: Classification
title: Clasificador Temporal de Meses y Franjas Horarias (dim_tiempo)
description: Clasificador controlado dim_tiempo (52 registros únicos) con contrato Table Schema v2.0 para cruces semánticos
  del E-Dossier OBSCD.
resource: /classifications/dim_tiempo.csv
tags:
- clasificacion
- dimension
- bolivia
- obscd
- dim_tiempo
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
  resource: /classifications/dim_tiempo.schema.json
  title: Table Schema v2.0 de dim_tiempo
x-odkn:
  labels:
    pref_label:
      es: Clasificador Temporal OBSCD
      en: OBSCD Temporal Classification
    alt_label:
      es:
      - dim_tiempo
      - Calendario y Franjas Horarias OBSCD
  metadata:
  - path: /classifications/datapackage.yaml
    sha256: bc65a3d18373b04f2360ae0d39fef7236a77859af8a8660bbf0c9b3c8fa6a796
    standard: datapackage/2.0
    format: yaml
  contracts:
  - path: /classifications/dim_tiempo.schema.json
    sha256: 6d11153a065715bbf1d8de821a60430f4e50b0081f2a985243dafc1738859492
    standard: tableschema/2.0
    format: json
  distributions:
  - path: /classifications/dim_tiempo.csv
    sha256: 8f012e7d1f0f3bcc1886d3821fc952cb3f7fff932abeca08017068cdc6997122
    byte_size: 6020
    media_type: text/csv
    format: csv
    title: Lista de códigos dim_tiempo (CSV)
  lineage:
  - relation: prov:wasGeneratedBy
    ref: https://raw.githubusercontent.com/andres-chirinos/obscd/main/src/obscd/semantics.py
    engine: python/pandas
    job: obscd-etl semantics
    repository: https://github.com/andres-chirinos/obscd
    title: Normalizador semántico y constructor dimensional (src/obscd/semantics.py)
    sha256: b816a7be2e926d60c34d611dc68709e2e272df0b67dbd157b14848133151437b
  relations:
  - predicate: skos:closeMatch
    ref: wd:Q186081
  - predicate: skos:related
    path: /concepts/tiempo.md
---

# Clasificador Temporal de Meses y Franjas Horarias (dim_tiempo)

## Propósito y Alcance

Catálogo temporal normalizado de meses calendario (`MES:01`–`MES:12`) y combinaciones de día ISO de la semana (`1`–`7`) por franjas horarias de 6 horas (`FRANJA:00_05`..`FRANJA:18_23`).

- **Registros actuales:** 52 entradas únicas.
- **Clave primaria:** `tiempo_concepto_id`.
- **Distribución local (UTF-8 LF):** [dim_tiempo.csv](dim_tiempo.csv).
- **Contrato físico:** [dim_tiempo.schema.json](dim_tiempo.schema.json)[^src-cls-schema] dentro de [datapackage.yaml](datapackage.yaml)[^src-cls-dp].

## Variables y Conceptos Enlazados

- **Vocabulario conceptual:** [Consultar documentación semántica](../concepts/tiempo.md)
- **Variables del dataset enlazadas:**
- [`anio`](../variables/anio.md)
- [`categoria_concepto_id`](../variables/categoria_concepto_id.md)

[^src-cls-dp]: Paquete Frictionless v2.0 local de clasificaciones OBSCD.
[^src-cls-schema]: Contrato Table Schema v2.0 de `dim_tiempo`.
