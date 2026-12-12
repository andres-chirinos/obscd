---
type: Classification
title: Clasificador de Unidades de Medida (dim_unidades)
description: Clasificador controlado dim_unidades (8 registros únicos) con contrato Table Schema v2.0 para cruces semánticos
  del E-Dossier OBSCD.
resource: /classifications/dim_unidades.csv
tags:
- clasificacion
- dimension
- bolivia
- obscd
- dim_unidades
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
  resource: /classifications/dim_unidades.schema.json
  title: Table Schema v2.0 de dim_unidades
x-odkn:
  labels:
    pref_label:
      es: Clasificador de Unidades de Medida OBSCD
      en: OBSCD Units of Measure Classification
    alt_label:
      es:
      - dim_unidades
      - Unidades QUDT OBSCD
  metadata:
  - path: /classifications/datapackage.yaml
    sha256: bc65a3d18373b04f2360ae0d39fef7236a77859af8a8660bbf0c9b3c8fa6a796
    standard: datapackage/2.0
    format: yaml
  contracts:
  - path: /classifications/dim_unidades.schema.json
    sha256: 065daa772692dd4f6cb2bb7681a23558fee40b4e9f524fb7edb40131a7a8e012
    standard: tableschema/2.0
    format: json
  distributions:
  - path: /classifications/dim_unidades.csv
    sha256: 02d2613685689caea2237b45a2248460fe82dc637c5caf7c48b12862ff80a81d
    byte_size: 1121
    media_type: text/csv
    format: csv
    title: Lista de códigos dim_unidades (CSV)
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
    ref: wd:Q47574
  - predicate: skos:relatedMatch
    ref: qudt:NUM
  - predicate: skos:related
    path: /concepts/unidades_medida.md
---

# Clasificador de Unidades de Medida (dim_unidades)

## Propósito y Alcance

Vocabulario metrológico controlado de conteos absolutos, tasas poblacionales (100k y 1k hab.), densidades territoriales (100 y 1000 km²), porcentajes, superficie y promedios diarios con URIs QUDT.

- **Registros actuales:** 8 entradas únicas.
- **Clave primaria:** `unidad_id`.
- **Distribución local (UTF-8 LF):** [dim_unidades.csv](dim_unidades.csv).
- **Contrato físico:** [dim_unidades.schema.json](dim_unidades.schema.json)[^src-cls-schema] dentro de [datapackage.yaml](datapackage.yaml)[^src-cls-dp].

## Variables y Conceptos Enlazados

- **Vocabulario conceptual:** [Consultar documentación semántica](../concepts/unidades_medida.md)
- **Variables del dataset enlazadas:**
- [`unidad_id`](../variables/unidad_id.md)

[^src-cls-dp]: Paquete Frictionless v2.0 local de clasificaciones OBSCD.
[^src-cls-schema]: Contrato Table Schema v2.0 de `dim_unidades`.
