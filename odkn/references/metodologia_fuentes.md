---
type: Reference
title: Metodología, Fuentes Institucionales y Notas al Pie
description: Compilación de fuentes estadísticas (Policía Boliviana y UNODC), alcance poblacional INE REV 2025 y notas metodológicas
  del E-Dossier.
tags:
- metodologia
- fuentes
- notas
- ine
- policia-boliviana
- unodc
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
sources:
- id: obscd-dossier
  resource: https://obscd.mingobierno.gob.bo/node/350
  title: E-Dossier de Seguridad Ciudadana — OBSCD
x-odkn:
  labels:
    pref_label:
      es: Metodología, Fuentes y Notas al Pie del E-Dossier OBSCD
      en: OBSCD E-Dossier Methodology, Sources and Footnotes
  relations:
  - predicate: skos:related
    path: /classifications/dim_cuadros.md
  - predicate: skos:related
    path: /rules/no_doble_conteo.md
  - predicate: skos:related
    path: /rules/datos_preliminares_2025.md
  - predicate: skos:related
    path: /rules/alcance_fuentes_unodc.md
---

# Metodología, Fuentes Institucionales y Notas al Pie

Compilación metodológica extraída dinámicamente del catálogo maestro [dim_cuadros](../classifications/dim_cuadros.md) del E-Dossier OBSCD[^obscd-dossier].

## Distribución de Fuentes en los 556 Cuadros

| Fuente | Cuadros |
| :--- | ---: |
| Policía Boliviana. | 551 |
| UNODC. | 5 |

## Consideraciones Metodológicas Clave

1. **Cifras Preliminares (`preliminar = TRUE`):** La gestión 2025 lleva el sufijo `(p)` en los cuadros nacionales y departamentales ([Datos Preliminares 2025](../rules/datos_preliminares_2025.md)).
2. **Proyecciones Poblacionales (INE REV 2025):** A partir de la gestión 2024, el cálculo de tasas poblacionales se realizó conforme a la población proyectada del INE revisión 2025.
3. **Comparativo Internacional (UNODC):** Los cuadros `1.1.1` a `1.1.5` provienen de UNODC para América Latina y el Caribe; su definición de homicidio intencional incluye asesinato, feminicidio, infanticidio y parricidio ([Alcance Fuentes UNODC](../rules/alcance_fuentes_unodc.md)).
4. **Anti-Doble-Conteo:** Nunca sumar cuadros de distinto `sujeto_estadistico` ni incluir filas con `es_total = TRUE` ([No Doble Conteo](../rules/no_doble_conteo.md)).

## Notas Metodológicas Capturadas de las Hojas Excel (29 notas únicas)

| Nota metodológica | Cuadros | Ejemplos |
| :--- | ---: | :--- |
| (p): Preliminar | 545 | 10.1.1.1, 10.1.1.2, 10.1.1.3, 10.1.1.4, 10.1.1.5... |
| (1): Comprende los delitos de Violencia Familiar/Doméstica, Violencia Económica y Violencia Patrimonial. | 93 | 3.1.1.1, 3.1.1.2, 3.1.1.3, 3.1.1.4, 3.1.1.5... |
| (1): Comprende los delitos de abuso sexual, acoso sexual, estupro, violación, violación de infante, niño, niña o adolescente y corrupción de niña, niño o adolescente. | 59 | 13.1.4.1, 13.1.4.3, 13.2.3.1, 13.3.4.1, 13.3.4.2... |
| (1): Comprende los delitos de asesinato, homicidio, feminicidio, parricidio e infanticidio. | 56 | 13.1.3.1, 13.1.3.3, 13.3.3.1, 13.3.3.2, 4.1.1.1... |
| (1): Comprende los delitos de lesiones gravísimas, lesiones graves y leves. | 56 | 13.1.7.1, 13.2.4.1, 13.3.7.1, 13.3.7.2, 8.1.1.1... |
| (1): Comprende los delitos de substracción de un menor o incapaz, rapto, secuestro y privación de libertad. | 56 | 13.1.6.1, 13.1.6.3, 13.3.6.1, 13.3.6.2, 7.1.1.1... |
| (1): Comprende los delitos de trata de personas, pornografía, proxenetismo, tráfico de personas, violencia sexual comercial. | 46 | 13.1.5.1, 13.1.5.3, 13.3.5.1, 13.3.5.2, 6.1.1.1... |
| (1): Incluye hurto, robo, robo agravado y abigeato, además de robo y robo agravado, de vehículos y motocicletas. | 45 | 13.1.1.1, 13.2.1.1, 13.2.5.1, 13.3.1.1, 13.3.8.1... |
| Nota: Los casos de denuncias de trata de personas pueden incluir las denuncias de personas desaparecidas registradas en la Policía Boliviana. | 43 | 6.1.1.1, 6.1.1.2, 6.1.1.3, 6.1.1.4, 6.1.1.5... |
| Nota: A partir de la gestión 2024 el cálculo de la tasa se realizó de acuerdo a la población proyectada del INE, REV 2025. | 21 | 13.1.1.1, 13.1.1.2, 13.1.1.3, 13.1.2.1, 13.1.2.2... |
| Nota: El cálculo de la tasa se realizó de acuerdo a la superficie en Km2 del Ministerio de la Presidencia - Viceministerio de autonomías. | 21 | 13.3.1.1, 13.3.1.2, 13.3.1.3, 13.3.10.1, 13.3.2.1... |
| (1): Comprende los delitos de tenencia y porte o portación Ilícita; tráfico ilícito de armas, tenencia, porte o portación y uso de armas no convencionales. | 15 | 10.1.1.1, 10.1.1.3, 10.1.1.4, 10.1.1.5, 10.2.1.1.1... |
| (2): Incluye abuelo, hermano, hijo, madre, nieto, padre, primo, sobrino y tío. | 10 | 3.1.2.4, 3.2.1.2.3, 3.2.2.2.3, 3.2.3.2.3, 3.2.4.2.3... |
| (3): Comprende los tipos de violencia contemplados en la Ley N° 348, en su Artículo 7. | 10 | 3.1.1.2, 3.2.1.1.2, 3.2.2.1.2, 3.2.3.1.2, 3.2.4.1.2... |
| (3): Incluye ahijado, amante, amigo, compadre, laboral, profesor y vecino. | 10 | 3.1.2.4, 3.2.1.2.3, 3.2.2.2.3, 3.2.3.2.3, 3.2.4.2.3... |
| (2): Los casos de violencia física, incluyen aquellos en los que se registraron como tipo de violencia física y psicológica. | 9 | 3.2.1.1.2, 3.2.2.1.2, 3.2.3.1.2, 3.2.4.1.2, 3.2.5.1.2... |
| (1): Los delitos de alta connotación social comprenden las denuncias de delitos de violencia familiar, delitos contra la vida, delitos contra la libertad sexual, trata de personas, delitos conexos y tráfico de personas, delitos contra la libertad, delitos contra las personas, delitos contra la propiedad que incluye robo de vehículos y motocicletas y robo agravado de vehículos y motocicletas, delitos de armas de fuego y avasallamiento. | 8 | 13.1.1.2, 13.1.1.3, 13.2.1.2, 13.2.1.3, 13.3.1.2... |
| Nota: La información corresponde a los datos más actualizados disponibles por la UNODC | 5 | 1.1.1, 1.1.2, 1.1.3, 1.1.4, 1.1.5 |
| Nota: No se consideran los casos con sexo indeterminado. | 4 | 3.1.2.6, 4.1.2.2, 4.3.2.3, 5.1.2.5 |
| (*): Comprende los delitos de abuso sexual, acoso sexual, estupro, violación, violación de infante, niño, niña o adolescente y corrupción de niña, niño o adolescente. | 2 | 1.1.3, 1.1.4 |
| (*): Comprende los delitos de asesinato, homicidio, feminicidio, parricidio e infanticidio. | 2 | 1.1.1, 1.1.2 |
| (1): Comprende los delitos de asesinato, asesinato por honor, agresión grave que causa la muerte, muerte como resultado de actividades terroristas, asesinato por motivos de dote, feminicidio, infanticidio, homicidio voluntario, ejecuciones extrajudiciales, muertes causadas por el uso excesivo de la fuerza por funcionarios encargados de hacer cumplir la ley u otros funcionarios estatales. | 2 | 1.1.1, 1.1.2 |
| (1): Comprende los delitos de violación con uso de fuerza, violación sin uso de fuerza, violación por presunción legal, otras formas de violación, agresión sexual física, agresión sexual no física, otras actos de agresión sexual no clasificados en otra parte. | 2 | 1.1.3, 1.1.4 |
| (*): Los casos de denuncias de trata de personas pueden incluir las denuncias de personas desaparecidas registradas en la Policía Boliviana. | 1 | 1.1.5 |
| (1): La tasa de feminicidios considera la población de mujeres de acuerdo a la población proyectada del INE, REV 2020. | 1 | 13.1.3.2 |
| (2): La tasa de infanticidios considera la población de niños y niñas desde su nacimiento hasta sus doce (12) años de acuerdo a la población proyectada del INE, REV 2020. | 1 | 13.1.3.2 |
| (2): Los casos de violencia física, incluyen aquellos en los que se registraron como tipo de violencia la física y psicológica. | 1 | 3.1.1.2 |
| Nota: El cálculo de la tasa se realizó de acuerdo a la población proyectada del INE, REV 2020, para la gestión 2024 se utilizaron los resultados del censo de población y vivienda | 1 | 13.1.4.2 |
| Nota: El cálculose realizó de acuerdo a la superficie en Km2 del Ministerio de la Presidencia - Viceministerio de autonomías. | 1 | 13.7.1.1 |

[^obscd-dossier]: E-Dossier de Seguridad Ciudadana — OBSCD.
