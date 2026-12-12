# Variables

Definiciones semánticas Contract-First enlazadas a los contratos físicos de [Datasets](../datasets/index.md) y [Clasificaciones](../classifications/index.md).

* [Código de Cuadro OBSCD (`cuadro`)](cuadro.md) - Clave foránea que identifica cada uno de los 556 cuadros o gráficos oficiales del E-Dossier OBSCD.
* [Ámbito Geográfico Normalizado (`ambito_id`)](ambito_id.md) - Identificador normalizado de la cobertura territorial de un cuadro (Bolivia, departamento boliviano o América Latina y el Caribe).
* [Clave Categórica Canónica Cruzable (`categoria_concepto_id`)](categoria_concepto_id.md) - Identificador semántico armonizado de la fila categórica (territorio, delito, demografía o tiempo) para cruces exactos entre cuadros.
* [Identificador Canónico de Unidad de Medida (`unidad_id`)](unidad_id.md) - Clave foránea hacia dim_unidades que distingue conteos absolutos, tasas poblacionales, densidades territoriales, porcentajes y promedios diarios.
* [Valor Numérico Observado (`valor`)](valor.md) - Magnitud numérica extraída de la celda de datos original (conteo absoluto, tasa, densidad, porcentaje o superficie).
* [Sujeto Estadístico Medido (`sujeto_estadistico`)](sujeto_estadistico.md) - Unidad de conteo del cuadro: hecho_denunciado, victima, sindicado, servidor_policial o infraestructura_policial.
* [Indicador de Fila Total Agregada (`es_total`)](es_total.md) - Bandera booleana que marca filas agregadas (TOTAL, Total, NACIONAL) presentes en las hojas Excel originales.
* [Nivel Jerárquico de Categoría (`nivel`)](nivel.md) - Profundidad jerárquica en la columna A de la tabla original (0 raíz/padre, 1 subcategoría indentada).
* [Año Calendario de la Observación (`anio`)](anio.md) - Gestión calendario entera (2019–2025) correspondiente a la serie estadística observada.
* [Indicador de Cifra Preliminar (`preliminar`)](preliminar.md) - Bandera booleana que identifica encabezados marcados con (p) en los cuadros oficiales OBSCD (gestión 2025).
* [Fila Física Base-1 en Excel (`excel_row`)](excel_row.md) - Coordenada entera base-1 de la fila de celda en la hoja Excel original para trazabilidad y reconstrucción biyectiva.

## Schema Index

| Resource | Column | Type | Local Variable | Relation |
| :--- | :--- | :--- | :--- | :--- |
| `dim_cuadros` | `ambito` | `string` | — | — |
| `dim_cuadros` | `ambito_id` | `string` | — | — |
| `dim_cuadros` | `ambito_iso` | `string` | — | — |
| `dim_cuadros` | `anio_max` | `integer` | — | — |
| `dim_cuadros` | `anio_min` | `integer` | — | — |
| `dim_cuadros` | `apartado` | `string` | — | — |
| `dim_cuadros` | `apartado_id` | `string` | — | — |
| `dim_cuadros` | `archivo` | `string` | — | — |
| `dim_cuadros` | `cuadro` | `string` | — | — |
| `dim_cuadros` | `dimension` | `string` | — | — |
| `dim_cuadros` | `dimension_id` | `string` | — | — |
| `dim_cuadros` | `elaboracion` | `string` | — | — |
| `dim_cuadros` | `fuente` | `string` | — | — |
| `dim_cuadros` | `hoja` | `string` | — | — |
| `dim_cuadros` | `notas` | `string` | — | — |
| `dim_cuadros` | `observaciones` | `integer` | — | — |
| `dim_cuadros` | `subapartado` | `string` | — | — |
| `dim_cuadros` | `sujeto_estadistico` | `string` | — | — |
| `dim_cuadros` | `tiene_preliminar` | `boolean` | — | — |
| `dim_cuadros` | `titulo` | `string` | — | — |
| `dim_cuadros` | `unidad` | `string` | — | — |
| `dim_cuadros` | `unidad_id` | `string` | — | — |
| `dim_cuadros` | `url_fuente` | `string (uri)` | — | — |
| `dim_delitos` | `concepto_uri` | `string (uri)` | — | — |
| `dim_delitos` | `cuadros` | `integer` | — | — |
| `dim_delitos` | `delito_concepto_id` | `string` | — | — |
| `dim_delitos` | `nombre_canonico` | `string` | — | — |
| `dim_delitos` | `observaciones` | `integer` | — | — |
| `dim_delitos` | `tipo_taxonomia` | `string` | — | — |
| `dim_delitos` | `variantes_crudas` | `string` | — | — |
| `dim_demografia` | `categoria_hoja` | `string` | — | — |
| `dim_demografia` | `codigo_estandar` | `string` | — | — |
| `dim_demografia` | `concepto_uri` | `string (uri)` | — | — |
| `dim_demografia` | `demografia_concepto_id` | `string` | — | — |
| `dim_demografia` | `dimension_id` | `string` | — | — |
| `dim_demografia` | `nombre_canonico` | `string` | — | — |
| `dim_demografia` | `observaciones` | `integer` | — | — |
| `dim_territorios` | `codigo_estandar` | `string` | — | — |
| `dim_territorios` | `concepto_uri` | `string (uri)` | — | — |
| `dim_territorios` | `departamento_iso` | `string` | — | — |
| `dim_territorios` | `nivel_territorial` | `string` | — | — |
| `dim_territorios` | `nombre_canonico` | `string` | — | — |
| `dim_territorios` | `territorio_id` | `string` | — | — |
| `dim_tiempo` | `codigo_estandar` | `string` | — | — |
| `dim_tiempo` | `concepto_uri` | `string (uri)` | — | — |
| `dim_tiempo` | `nombre_canonico` | `string` | — | — |
| `dim_tiempo` | `observaciones` | `integer` | — | — |
| `dim_tiempo` | `tiempo_concepto_id` | `string` | — | — |
| `dim_tiempo` | `tipo_tiempo` | `string` | — | — |
| `dim_unidades` | `cuadros` | `integer` | — | — |
| `dim_unidades` | `descripcion` | `string` | — | — |
| `dim_unidades` | `observaciones` | `integer` | — | — |
| `dim_unidades` | `unidad` | `string` | — | — |
| `dim_unidades` | `unidad_id` | `string` | — | — |
| `dim_unidades` | `unidad_uri` | `string (uri)` | — | — |
| `metricas_departamentales_resumen` | `acumulado_2019_2025p` | `integer` | — | — |
| `metricas_departamentales_resumen` | `ambito_iso` | `string` | — | — |
| `metricas_departamentales_resumen` | `cagr_2019_2024_pct` | `number` | — | — |
| `metricas_departamentales_resumen` | `cagr_2019_2025p_pct` | `number` | — | — |
| `metricas_departamentales_resumen` | `delta_share_2019_2025p_pp` | `number` | — | — |
| `metricas_departamentales_resumen` | `densidad_territorial_2024` | `number` | — | — |
| `metricas_departamentales_resumen` | `densidad_territorial_2025p` | `number` | — | — |
| `metricas_departamentales_resumen` | `densidad_unidad` | `string` | — | — |
| `metricas_departamentales_resumen` | `departamento` | `string` | — | — |
| `metricas_departamentales_resumen` | `lq_2024` | `number` | — | — |
| `metricas_departamentales_resumen` | `lq_2025p` | `number` | — | — |
| `metricas_departamentales_resumen` | `mann_kendall_p` | `number` | — | — |
| `metricas_departamentales_resumen` | `mann_kendall_tau` | `number` | — | — |
| `metricas_departamentales_resumen` | `prom_diario_2024` | `number` | — | — |
| `metricas_departamentales_resumen` | `prom_diario_2025p` | `number` | — | — |
| `metricas_departamentales_resumen` | `rebote_2020_2025p_pct` | `number` | — | — |
| `metricas_departamentales_resumen` | `serie_id` | `string` | — | — |
| `metricas_departamentales_resumen` | `serie_nombre` | `string` | — | — |
| `metricas_departamentales_resumen` | `share_nac_2019_pct` | `number` | — | — |
| `metricas_departamentales_resumen` | `share_nac_2024_pct` | `number` | — | — |
| `metricas_departamentales_resumen` | `share_nac_2025p_pct` | `number` | — | — |
| `metricas_departamentales_resumen` | `tasa_100k_2019` | `number` | — | — |
| `metricas_departamentales_resumen` | `tasa_100k_2024` | `number` | — | — |
| `metricas_departamentales_resumen` | `tasa_100k_2025p` | `number` | — | — |
| `metricas_departamentales_resumen` | `tasa_100k_fuente` | `string` | — | — |
| `metricas_departamentales_resumen` | `tendencia_mk` | `string` | — | — |
| `metricas_departamentales_resumen` | `theil_sen_anual` | `number` | — | — |
| `metricas_departamentales_resumen` | `v2019` | `integer` | — | — |
| `metricas_departamentales_resumen` | `v2020` | `integer` | — | — |
| `metricas_departamentales_resumen` | `v2021` | `integer` | — | — |
| `metricas_departamentales_resumen` | `v2022` | `integer` | — | — |
| `metricas_departamentales_resumen` | `v2023` | `integer` | — | — |
| `metricas_departamentales_resumen` | `v2024` | `integer` | — | — |
| `metricas_departamentales_resumen` | `v2025p` | `integer` | — | — |
| `metricas_departamentales_resumen` | `var_2019_2024_pct` | `number` | — | — |
| `metricas_departamentales_resumen` | `var_2019_2025p_pct` | `number` | — | — |
| `metricas_departamentales_resumen` | `yoy_2024_2025p_pct` | `number` | — | — |
| `metricas_municipales_completas` | `acumulado_2019_2025p` | `integer` | — | — |
| `metricas_municipales_completas` | `apartado` | `string` | — | — |
| `metricas_municipales_completas` | `apartado_id` | `string` | — | — |
| `metricas_municipales_completas` | `cagr_2019_2024_pct` | `number` | — | — |
| `metricas_municipales_completas` | `cagr_2019_2025p_pct` | `number` | — | — |
| `metricas_municipales_completas` | `departamento` | `string` | — | — |
| `metricas_municipales_completas` | `departamento_iso` | `string` | — | — |
| `metricas_municipales_completas` | `es_capital_o_el_alto` | `boolean` | — | — |
| `metricas_municipales_completas` | `es_resto_municipios` | `boolean` | — | — |
| `metricas_municipales_completas` | `flag_bo_h_propiedad_na` | `boolean` | — | — |
| `metricas_municipales_completas` | `fuente_cuadro` | `string` | — | — |
| `metricas_municipales_completas` | `mann_kendall_p` | `number` | — | — |
| `metricas_municipales_completas` | `mann_kendall_tau` | `number` | — | — |
| `metricas_municipales_completas` | `municipio` | `string` | — | — |
| `metricas_municipales_completas` | `municipio_id` | `string` | — | — |
| `metricas_municipales_completas` | `rebote_2020_2025p_pct` | `number` | — | — |
| `metricas_municipales_completas` | `share_depto_2019_pct` | `number` | — | — |
| `metricas_municipales_completas` | `share_depto_2024_pct` | `number` | — | — |
| `metricas_municipales_completas` | `share_depto_2025p_pct` | `number` | — | — |
| `metricas_municipales_completas` | `theil_sen_anual` | `number` | — | — |
| `metricas_municipales_completas` | `v2019` | `integer` | — | — |
| `metricas_municipales_completas` | `v2020` | `integer` | — | — |
| `metricas_municipales_completas` | `v2021` | `integer` | — | — |
| `metricas_municipales_completas` | `v2022` | `integer` | — | — |
| `metricas_municipales_completas` | `v2023` | `integer` | — | — |
| `metricas_municipales_completas` | `v2024` | `integer` | — | — |
| `metricas_municipales_completas` | `v2025p` | `integer` | — | — |
| `metricas_municipales_completas` | `var_2019_2024_pct` | `number` | — | — |
| `metricas_municipales_completas` | `var_2019_2025p_pct` | `number` | — | — |
| `metricas_municipales_completas` | `yoy_2024_2025p_pct` | `number` | — | — |
| `obscd_dossier` | `ambito` | `string` | — | — |
| `obscd_dossier` | `ambito_id` | `string` | [ambito_id.md](ambito_id.md) | `dct:conformsTo` -> `/classifications/dim_territorios.md` |
| `obscd_dossier` | `ambito_ine_depto` | `string` | — | — |
| `obscd_dossier` | `ambito_iso` | `string` | — | — |
| `obscd_dossier` | `ambito_uri` | `string (uri)` | — | — |
| `obscd_dossier` | `anio` | `integer` | [anio.md](anio.md) | `dct:conformsTo` -> `/classifications/dim_tiempo.md`; `skos:closeMatch` -> `wd:Q186081` |
| `obscd_dossier` | `apartado` | `string` | — | — |
| `obscd_dossier` | `apartado_id` | `string` | — | — |
| `obscd_dossier` | `archivo` | `string` | — | — |
| `obscd_dossier` | `categoria` | `string` | — | — |
| `obscd_dossier` | `categoria_codigo_estandar` | `string` | — | — |
| `obscd_dossier` | `categoria_concepto_id` | `string` | [categoria_concepto_id.md](categoria_concepto_id.md) | — |
| `obscd_dossier` | `categoria_concepto_uri` | `string (uri)` | — | — |
| `obscd_dossier` | `categoria_hoja` | `string` | — | — |
| `obscd_dossier` | `categoria_hoja_normalizada` | `string` | — | — |
| `obscd_dossier` | `categoria_normalizada` | `string` | — | — |
| `obscd_dossier` | `categoria_padre` | `string` | — | — |
| `obscd_dossier` | `columna_header` | `string` | — | — |
| `obscd_dossier` | `cuadro` | `string` | [cuadro.md](cuadro.md) | `dct:conformsTo` -> `/classifications/dim_cuadros.md` |
| `obscd_dossier` | `dimension` | `string` | — | — |
| `obscd_dossier` | `dimension_id` | `string` | — | — |
| `obscd_dossier` | `elaboracion` | `string` | — | — |
| `obscd_dossier` | `es_total` | `boolean` | [es_total.md](es_total.md) | — |
| `obscd_dossier` | `excel_col` | `integer` | — | — |
| `obscd_dossier` | `excel_row` | `integer` | [excel_row.md](excel_row.md) | — |
| `obscd_dossier` | `fecha` | `date (%Y-%m-%d)` | — | — |
| `obscd_dossier` | `fuente` | `string` | — | — |
| `obscd_dossier` | `hoja` | `string` | — | — |
| `obscd_dossier` | `id` | `string` | — | — |
| `obscd_dossier` | `nivel` | `integer` | [nivel.md](nivel.md) | — |
| `obscd_dossier` | `periodo` | `string` | — | — |
| `obscd_dossier` | `preliminar` | `boolean` | [preliminar.md](preliminar.md) | — |
| `obscd_dossier` | `subapartado` | `string` | — | — |
| `obscd_dossier` | `sujeto_estadistico` | `string` | [sujeto_estadistico.md](sujeto_estadistico.md) | — |
| `obscd_dossier` | `titulo` | `string` | — | — |
| `obscd_dossier` | `unidad` | `string` | — | — |
| `obscd_dossier` | `unidad_id` | `string` | [unidad_id.md](unidad_id.md) | `dct:conformsTo` -> `/classifications/dim_unidades.md`; `skos:closeMatch` -> `wd:Q47574` |
| `obscd_dossier` | `unidad_uri` | `string (uri)` | — | — |
| `obscd_dossier` | `valor` | `number` | [valor.md](valor.md) | — |
