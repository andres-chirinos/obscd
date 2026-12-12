---
type: Rule
title: Regla Normativa Anti-Doble-Conteo y Jerarquías
description: Restricciones obligatorias sobre es_total, nivel, sujeto_estadistico y unidad_id para evitar duplicación al agregar
  observaciones OBSCD.
tags:
- rule
- anti-doble-conteo
- agregacion
- calidad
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
      es: Regla Anti-Doble-Conteo OBSCD
      en: OBSCD Anti-Double-Counting Rule
  relations:
  - predicate: skos:related
    path: /variables/es_total.md
  - predicate: skos:related
    path: /variables/nivel.md
  - predicate: skos:related
    path: /variables/sujeto_estadistico.md
  - predicate: skos:related
    path: /variables/unidad_id.md
---

# Regla Normativa Anti-Doble-Conteo y Jerarquías

## Reglas Obligatorias de Consulta

Para toda agregación sobre [E-Dossier OBSCD](../datasets/obscd_dossier.md) conforme a [Metodología y Fuentes](../references/metodologia_fuentes.md)[^src-metodologia]:

1. **Excluir totales precalculados:** Aplique siempre `WHERE es_total = FALSE` antes de ejecutar `SUM(valor)`. Las filas `TOTAL`, `Total` y `NACIONAL` coexisten con sus componentes para preservar invertibilidad Excel ([es_total](../variables/es_total.md)).
2. **Fijar un único nivel jerárquico:** En cuadros bivariados con subtotales padre numéricos (ej. `3.1.2.2`, `Hombres` en `nivel = 0` y grupos etarios en `nivel = 1`), filtre estrictamente `nivel = 1` o `nivel = 0`, nunca ambos ([nivel](../variables/nivel.md)).
3. **No sumar distintos sujetos estadísticos:** Nunca mezcle `hecho_denunciado`, `victima`, `sindicado`, `servidor_policial` e `infraestructura_policial` en una misma suma ([sujeto_estadistico](../variables/sujeto_estadistico.md)).
4. **No mezclar escalas de unidad:** Restrinja toda suma aditiva a `unidad_id = 'numero'`; jamás sume tasas o densidades ([unidad_id](../variables/unidad_id.md)).
5. **No sumar cuadros que cubren la misma población desde ejes distintos:** Cada cuadro (`cuadro`) desagrega un mismo universo por una dimensión distinta (departamento, delito, mes, sexo/edad); agregue siempre dentro de un único `cuadro` o cruce mediante claves canónicas.

[^src-metodologia]: Compilación metodológica del E-Dossier OBSCD (`references/metodologia_fuentes.md`).
