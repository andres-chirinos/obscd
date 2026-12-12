---
type: Classification
title: Clasificador Territorial Armonizado (dim_territorios)
description: Clasificador controlado dim_territorios (155 registros únicos) con contrato Table Schema v2.0 para cruces semánticos
  del E-Dossier OBSCD.
resource: /classifications/dim_territorios.csv
tags:
- clasificacion
- dimension
- bolivia
- obscd
- dim_territorios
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
  resource: /classifications/dim_territorios.schema.json
  title: Table Schema v2.0 de dim_territorios
x-odkn:
  labels:
    pref_label:
      es: Clasificador Territorial OBSCD
      en: OBSCD Harmonized Territory Classification
    alt_label:
      es:
      - dim_territorios
      - Maestro Geográfico Bolivia ISO/INE
  metadata:
  - path: /classifications/datapackage.yaml
    sha256: bc65a3d18373b04f2360ae0d39fef7236a77859af8a8660bbf0c9b3c8fa6a796
    standard: datapackage/2.0
    format: yaml
  contracts:
  - path: /classifications/dim_territorios.schema.json
    sha256: 96324ca292e47fa1cde6ba06cabbb357ab188147b01b31050be398611f1eb188
    standard: tableschema/2.0
    format: json
  distributions:
  - path: /classifications/dim_territorios.csv
    sha256: d4a401eb217689e1505e19da0725d80021c98947f6bb9d2a6f71e1bdee7d0651
    byte_size: 15434
    media_type: text/csv
    format: csv
    title: Lista de códigos dim_territorios (CSV)
  lineage:
  - relation: prov:wasGeneratedBy
    ref: https://raw.githubusercontent.com/andres-chirinos/obscd/main/src/obscd/semantics.py
    engine: python/pandas
    job: obscd-etl semantics
    repository: https://github.com/andres-chirinos/obscd
    title: Normalizador semántico y constructor dimensional (src/obscd/semantics.py)
    sha256: b816a7be2e926d60c34d611dc68709e2e272df0b67dbd157b14848133151437b
  relations:
  - predicate: dct:spatial
    ref: wd:Q750
  - predicate: skos:closeMatch
    ref: wd:Q12585
  - predicate: skos:related
    path: /concepts/territorio.md
---

# Clasificador Territorial Armonizado (dim_territorios)

## Propósito y Alcance

Lista de códigos geográficos que unifica países de América Latina y el Caribe (ISO 3166-1 alpha-3), los 9 departamentos de Bolivia (ISO 3166-2:BO y códigos INE 01–09) y municipios desambiguados mediante el prefijo departamental `BO-X:<MUNICIPIO>`.

- **Registros actuales:** 155 entradas únicas.
- **Clave primaria:** `territorio_id`.
- **Distribución local (UTF-8 LF):** [dim_territorios.csv](dim_territorios.csv).
- **Contrato físico:** [dim_territorios.schema.json](dim_territorios.schema.json)[^src-cls-schema] dentro de [datapackage.yaml](datapackage.yaml)[^src-cls-dp].

## Variables y Conceptos Enlazados

- **Vocabulario conceptual:** [Consultar documentación semántica](../concepts/territorio.md)
- **Variables del dataset enlazadas:**
- [`ambito_id`](../variables/ambito_id.md)
- [`categoria_concepto_id`](../variables/categoria_concepto_id.md)

[^src-cls-dp]: Paquete Frictionless v2.0 local de clasificaciones OBSCD.
[^src-cls-schema]: Contrato Table Schema v2.0 de `dim_territorios`.
