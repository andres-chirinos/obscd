---
type: Metric
title: Tasas, Densidades y Promedios Diarios
description: Indicadores normalizados por población (100k o 1k hab.), superficie (100
  o 1000 km²) y tiempo (365 días).
tags:
- metrica
- tasas
- densidad
- indicadores
status: stable
generated:
  by: process:obscd-etl
  at: '2026-11-27T04:27:44Z'
verified:
- by: process:unpivotr-invertibility
  at: '2026-11-27T04:27:44Z'
---

# Tasas, Densidades y Promedios Diarios

## Fórmulas de Referencia (Apartado 13 e Internacional)

- **Tasa por 100.000 habitantes (`tasa_100k_hab`):**
  $$\text{Tasa}_{100\text{k}} = \frac{\text{Denuncias}}{\text{Población proyectada INE}} \times 100\,000$$
- **Densidad territorial (`tasa_100_km2`, `tasa_1000_km2`):**
  $$\text{Densidad}_k = \frac{\text{Denuncias}}{\text{Superficie (km}^2\text{)}} \times k$$
- **Promedio diario (`promedio_diario_anual`):**
  $$\text{Denuncias por día} = \frac{\text{Denuncias anuales}}{365}$$

Consulte las definiciones completas en [unidades de medida](../../concepts/dimensions/unidades_medida.md).
