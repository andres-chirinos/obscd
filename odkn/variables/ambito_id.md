---
type: Variable
title: Ámbito Geográfico Normalizado (`ambito_id`)
description: Identificador normalizado de la cobertura territorial de un cuadro (Bolivia, departamento boliviano o América
  Latina y el Caribe).
resource: /datasets/datapackage.yaml#obscd_dossier/ambito_id
tags:
- variable
- territorio
- ambito
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
sources:
- id: src-dp
  resource: /datasets/datapackage.yaml
  title: Paquete Frictionless v2.0 de datasets OBSCD
x-odkn:
  labels:
    pref_label:
      es: Ámbito Geográfico Normalizado (`ambito_id`)
    alt_label:
      es:
      - ambito_id
  relations:
  - predicate: dct:conformsTo
    path: /classifications/dim_territorios.md
  - predicate: dct:spatial
    ref: wd:Q750
  - predicate: skos:related
    path: /concepts/territorio.md
---

# Ámbito Geográfico Normalizado (`ambito_id`)

## Semántica y Uso Analítico

Representa la jurisdicción declarada en el título del cuadro (`bolivia`, los 9 departamentos bolivianos o `america_latina_y_el_caribe`), complementada por `ambito_iso` (`BO`, `BO-H`..`BO-N`, `ALC`), `ambito_ine_depto` (`00`, `01`–`09`) y `ambito_uri` (Wikidata) dentro de [E-Dossier OBSCD](../datasets/obscd_dossier.md)[^src-dp].

## Interoperabilidad

- Enlaza con [dim_territorios](../classifications/dim_territorios.md) y con las reglas de [Taxonomía Territorial](../concepts/territorio.md).
- Permite cruzar datos nacionales frente a desgloses departamentales y enlazar directamente con proyecciones del INE y el Censo 2024.

[^src-dp]: Contrato Frictionless Data Package v2.0 (`datasets/datapackage.yaml`).
