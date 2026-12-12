---
type: Concept
title: Seguridad Ciudadana y Estadística Criminal en Bolivia
description: Dominio conceptual que articula los registros administrativos de denuncias policiales, víctimas, sindicados,
  capacidad policial e indicadores comparados del OBSCD.
tags:
- seguridad-ciudadana
- bolivia
- obscd
- dominio
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
x-odkn:
  labels:
    pref_label:
      es: Seguridad Ciudadana (Bolivia)
      en: Citizen Security (Bolivia)
    alt_label:
      es:
      - Estadística Criminal Bolivia
      - Seguridad Pública OBSCD
  relations:
  - predicate: dct:spatial
    ref: wd:Q750
  - predicate: skos:closeMatch
    ref: wd:Q83267
  - predicate: skos:relatedMatch
    ref: schema:GovernmentData
  - predicate: skos:narrower
    path: /concepts/territorio.md
  - predicate: skos:narrower
    path: /concepts/delito.md
  - predicate: skos:narrower
    path: /concepts/demografia.md
---

# Seguridad Ciudadana y Estadística Criminal en Bolivia

## Alcance Conceptual

El dominio de **Seguridad Ciudadana** en el E-Dossier del **Observatorio Boliviano de Seguridad Ciudadana y Lucha Contra las Drogas (OBSCD)** agrupa estadísticas administrativas sobre criminalidad denunciada, violencia familiar y sexual, delitos contra la vida y la propiedad, trata y tráfico, armas de fuego, avasallamientos, recursos policiales e indicadores poblacionales y territoriales.

## Articulación en el Grafo ODKN

- **Dataset principal:** [E-Dossier OBSCD](../datasets/obscd_dossier.md).
- **Dimensiones semánticas:** [Territorio](territorio.md), [Delito](delito.md), [Demografía](demografia.md), [Tiempo](tiempo.md) y [Unidades de Medida](unidades_medida.md).
- **Reglas normativas:** [No Doble Conteo](../rules/no_doble_conteo.md), [Datos Preliminares 2025](../rules/datos_preliminares_2025.md) y [Alcance Fuentes UNODC](../rules/alcance_fuentes_unodc.md).
- **Metodología y estudios:** [Metodología y Fuentes](../references/metodologia_fuentes.md) e [Informes y Estudios](../references/informes_y_estudios.md).
