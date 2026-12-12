---
type: Classification
title: Clasificador de Delitos, Grupos Penales y Violencia (dim_delitos)
description: Clasificador controlado dim_delitos (103 registros únicos) con contrato Table Schema v2.0 para cruces semánticos
  del E-Dossier OBSCD.
resource: /classifications/dim_delitos.csv
tags:
- clasificacion
- dimension
- bolivia
- obscd
- dim_delitos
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
  resource: /classifications/dim_delitos.schema.json
  title: Table Schema v2.0 de dim_delitos
x-odkn:
  labels:
    pref_label:
      es: Clasificador de Delitos y Violencia OBSCD
      en: OBSCD Crime and Violence Classification
    alt_label:
      es:
      - dim_delitos
      - Taxonomía Delictiva OBSCD
  metadata:
  - path: /classifications/datapackage.yaml
    sha256: bc65a3d18373b04f2360ae0d39fef7236a77859af8a8660bbf0c9b3c8fa6a796
    standard: datapackage/2.0
    format: yaml
  contracts:
  - path: /classifications/dim_delitos.schema.json
    sha256: d106859e5384521d5e0a3790c5fa12e12c4e01db09d6ba906c1a1ae68f929524
    standard: tableschema/2.0
    format: json
  distributions:
  - path: /classifications/dim_delitos.csv
    sha256: e1e15a84b7bea2b1f87ef02f4686173d552cc410f556c9038c6cde10cee2ddc2
    byte_size: 20864
    media_type: text/csv
    format: csv
    title: Lista de códigos dim_delitos (CSV)
  lineage:
  - relation: prov:wasGeneratedBy
    ref: https://raw.githubusercontent.com/andres-chirinos/obscd/main/src/obscd/semantics.py
    engine: python/pandas
    job: obscd-etl semantics
    repository: https://github.com/andres-chirinos/obscd
    title: Normalizador semántico y constructor dimensional (src/obscd/semantics.py)
    sha256: b816a7be2e926d60c34d611dc68709e2e272df0b67dbd157b14848133151437b
  relations:
  - predicate: dcat:theme
    ref: wd:Q83267
  - predicate: skos:related
    path: /concepts/delito.md
---

# Clasificador de Delitos, Grupos Penales y Violencia (dim_delitos)

## Propósito y Alcance

Vocabulario controlado de tipos penales, grupos de delitos de alta connotación social y tipos de violencia que unifica variantes ortográficas, normalización Unicode NFC y notas al pie.

- **Registros actuales:** 103 entradas únicas.
- **Clave primaria:** `delito_concepto_id`.
- **Distribución local (UTF-8 LF):** [dim_delitos.csv](dim_delitos.csv).
- **Contrato físico:** [dim_delitos.schema.json](dim_delitos.schema.json)[^src-cls-schema] dentro de [datapackage.yaml](datapackage.yaml)[^src-cls-dp].

## Variables y Conceptos Enlazados

- **Vocabulario conceptual:** [Consultar documentación semántica](../concepts/delito.md)
- **Variables del dataset enlazadas:**
- [`categoria_concepto_id`](../variables/categoria_concepto_id.md)

[^src-cls-dp]: Paquete Frictionless v2.0 local de clasificaciones OBSCD.
[^src-cls-schema]: Contrato Table Schema v2.0 de `dim_delitos`.
