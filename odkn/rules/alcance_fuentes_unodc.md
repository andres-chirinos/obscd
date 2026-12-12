---
type: Rule
title: Regla de Separación entre Fuentes Policía Boliviana y UNODC
description: Delimitación metodológica entre los cuadros nacionales/subnacionales de la Policía Boliviana y los cuadros comparativos
  internacionales de UNODC (1.1.1–1.1.5).
tags:
- rule
- unodc
- policia-boliviana
- comparabilidad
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
      es: Regla de Alcance Policía Boliviana vs UNODC
      en: Policía Boliviana vs UNODC Source Scope Rule
  relations:
  - predicate: skos:related
    path: /classifications/dim_cuadros.md
  - predicate: skos:related
    path: /references/metodologia_fuentes.md
---

# Regla de Separación entre Fuentes Policía Boliviana y UNODC

## Separación de Dominios Estadísticos

El E-Dossier OBSCD integra dos fuentes estadísticas con definiciones y cobertura diferenciadas ([Metodología y Fuentes](../references/metodologia_fuentes.md)[^src-metodologia]):

1. **Policía Boliviana (551 cuadros en la extracción actual):** Registros administrativos de denuncias, víctimas, sindicados y capacidad policial en Bolivia (`ambito_iso` en `BO` y `BO-H`..`BO-N`).
2. **UNODC (5 cuadros en la extracción actual, apartado `01`, cuadros `1.1.1` a `1.1.5`):** Comparativo internacional de América Latina y el Caribe (`ambito_iso = 'ALC'`), cuya categoría de **homicidio intencional** agrupa asesinato, feminicidio, infanticidio y parricidio bajo el estándar internacional ICCS.

**Regla:** Nunca agregue ni concilie directamente tasas o conteos de los cuadros `1.1.1`–`1.1.5` (UNODC) con los cuadros internos del apartado `04 Delitos contra la vida` (Policía Boliviana) sin documentar la equivalencia de definiciones operativas.

[^src-metodologia]: Compilación metodológica del E-Dossier OBSCD (`references/metodologia_fuentes.md`).
