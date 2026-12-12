---
type: Classification
title: Clasificador Demográfico y Conductual (dim_demografia)
description: Clasificador controlado dim_demografia (50 registros únicos) con contrato Table Schema v2.0 para cruces semánticos
  del E-Dossier OBSCD.
resource: /classifications/dim_demografia.csv
tags:
- clasificacion
- dimension
- bolivia
- obscd
- dim_demografia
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
  resource: /classifications/dim_demografia.schema.json
  title: Table Schema v2.0 de dim_demografia
x-odkn:
  labels:
    pref_label:
      es: Clasificador Demográfico y Conductual OBSCD
      en: OBSCD Demographic and Behavioral Classification
    alt_label:
      es:
      - dim_demografia
      - Catálogo de Sexo, Edad y Temperancia
  metadata:
  - path: /classifications/datapackage.yaml
    sha256: bc65a3d18373b04f2360ae0d39fef7236a77859af8a8660bbf0c9b3c8fa6a796
    standard: datapackage/2.0
    format: yaml
  contracts:
  - path: /classifications/dim_demografia.schema.json
    sha256: c90f3e6b4c891116a3e4ce8c08105617ccf7591d4ee4f72a64899fcb8207eed0
    standard: tableschema/2.0
    format: json
  distributions:
  - path: /classifications/dim_demografia.csv
    sha256: 09cfbadb12025dfae1b0c3c4026ab2585860c5358acc38e8147f032b588fa97f
    byte_size: 6381
    media_type: text/csv
    format: csv
    title: Lista de códigos dim_demografia (CSV)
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
    ref: wd:Q37732
  - predicate: skos:related
    path: /concepts/demografia.md
---

# Clasificador Demográfico y Conductual (dim_demografia)

## Propósito y Alcance

Lista controlada de categorías de sexo (ISO 5218 M/F/U), grupos de edad, estado de temperancia y relación víctima-agresor para cruces demográficos entre víctimas y sindicados.

- **Registros actuales:** 50 entradas únicas.
- **Clave primaria:** `demografia_concepto_id`.
- **Distribución local (UTF-8 LF):** [dim_demografia.csv](dim_demografia.csv).
- **Contrato físico:** [dim_demografia.schema.json](dim_demografia.schema.json)[^src-cls-schema] dentro de [datapackage.yaml](datapackage.yaml)[^src-cls-dp].

## Variables y Conceptos Enlazados

- **Vocabulario conceptual:** [Consultar documentación semántica](../concepts/demografia.md)
- **Variables del dataset enlazadas:**
- [`categoria_concepto_id`](../variables/categoria_concepto_id.md)
- [`sujeto_estadistico`](../variables/sujeto_estadistico.md)

[^src-cls-dp]: Paquete Frictionless v2.0 local de clasificaciones OBSCD.
[^src-cls-schema]: Contrato Table Schema v2.0 de `dim_demografia`.
