---
type: Rule
title: Regla sobre Cifras Preliminares 2025(p) y Proyecciones INE REV 2025
description: Criterios metodológicos para interpretar la gestión preliminar 2025(p) y el cambio de denominador poblacional
  INE REV 2025 desde 2024.
tags:
- rule
- preliminar
- ine
- '2025'
- series-temporales
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
sources:
- id: src-metodologia
  resource: /references/metodologia_fuentes.md
  title: Metodología, Fuentes Institucionales y Notas al Pie
x-odkn:
  labels:
    pref_label:
      es: Regla de Cifras Preliminares 2025(p) e INE REV 2025
      en: 2025(p) Preliminary Figures and INE REV 2025 Rule
  relations:
  - predicate: skos:related
    path: /variables/preliminar.md
  - predicate: skos:related
    path: /variables/anio.md
  - predicate: skos:related
    path: /metrics/tasas_e_indicadores.md
---

# Regla sobre Cifras Preliminares 2025(p) y Proyecciones INE REV 2025

## Alcance Normativo

Al analizar series longitudinales en [E-Dossier OBSCD](../datasets/obscd_dossier.md) conforme a [Metodología y Fuentes](../references/metodologia_fuentes.md)[^src-metodologia]:

1. **Etiquetado obligatorio de cifras preliminares:** Toda observación de la gestión `2025` proviene de columnas marcadas con `(p)` y lleva `preliminar = TRUE` ([preliminar](../variables/preliminar.md)). Todo reporte o cálculo que incluya 2025 debe indicar explícitamente su carácter preliminar (`2025p`) y presentar además el cierre consolidado `2019–2024` cuando se estimen variaciones de largo plazo.
2. **Ruptura de denominador poblacional desde 2024:** A partir de la gestión 2024, el OBSCD calcula las tasas poblacionales (`tasa_100k_hab`, `tasa_1000_hab`) con la población proyectada del **INE revisión 2025**. Las comparaciones de tasas 2019–2023 frente a 2024–2025(p) deben advertir este cambio de proyección demográfica.

[^src-metodologia]: Compilación metodológica del E-Dossier OBSCD (`references/metodologia_fuentes.md`).
